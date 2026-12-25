"""Authentication primitives for PROJETA AI."""
from __future__ import annotations
import base64, hashlib, hmac, json, os, secrets, time, threading
from collections import deque
from typing import Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from .database import get_db
from .models import Membership, User

_ALGORITHM = "HS256"
_ITERATIONS = 310_000
_TOKEN_TTL_SECONDS = int(os.getenv("PROJETA_TOKEN_TTL_SECONDS", "3600"))
_bearer = HTTPBearer(auto_error=False)

_LOGIN_MAX_ATTEMPTS = int(os.getenv("PROJETA_LOGIN_MAX_ATTEMPTS", "5"))
_LOGIN_WINDOW_SECONDS = int(os.getenv("PROJETA_LOGIN_WINDOW_SECONDS", "900"))
_login_failures: dict[str, deque[float]] = {}
_login_lock = threading.Lock()


def login_retry_after(client_key: str) -> int:
    """Return remaining lockout seconds for a client key, or zero when allowed.

    This in-process limiter is suitable for the single-instance local deployment.
    Multi-worker or multi-instance deployments must enforce an equivalent limit
    at a shared gateway or with shared storage.
    """
    now = time.monotonic()
    with _login_lock:
        expired_keys = []
        for key, attempts in _login_failures.items():
            while attempts and now - attempts[0] >= _LOGIN_WINDOW_SECONDS:
                attempts.popleft()
            if not attempts:
                expired_keys.append(key)
        for key in expired_keys:
            _login_failures.pop(key, None)
        attempts = _login_failures.get(client_key, deque())
        if len(attempts) < _LOGIN_MAX_ATTEMPTS:
            return 0
        return max(1, int(_LOGIN_WINDOW_SECONDS - (now - attempts[0])))


def record_login_failure(client_key: str) -> None:
    now = time.monotonic()
    with _login_lock:
        attempts = _login_failures.setdefault(client_key, deque())
        while attempts and now - attempts[0] >= _LOGIN_WINDOW_SECONDS:
            attempts.popleft()
        attempts.append(now)


def reset_login_failures(client_key: str) -> None:
    with _login_lock:
        _login_failures.pop(client_key, None)


def _secret() -> bytes:
    value = os.getenv("PROJETA_SECRET_KEY", "")
    if len(value) < 32:
        raise RuntimeError("PROJETA_SECRET_KEY doit contenir au moins 32 caractères.")
    return value.encode("utf-8")

def hash_password(password: str) -> str:
    if len(password) < 12:
        raise ValueError("Le mot de passe doit contenir au moins 12 caractères.")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    return "pbkdf2_sha256$" + str(_ITERATIONS) + "$" + base64.urlsafe_b64encode(salt).decode() + "$" + base64.urlsafe_b64encode(digest).decode()

def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, digest_text = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_text)
        # Bound work factors loaded from the database to prevent malformed hashes
        # from turning login verification into an unbounded CPU operation.
        if not 100_000 <= iterations <= 1_000_000:
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode())
        expected = base64.urlsafe_b64decode(digest_text.encode())
        if len(salt) != 16 or len(expected) != hashlib.sha256().digest_size:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False

def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def create_access_token(user_id: int, organization_id: int, role: str, token_version: int = 0) -> str:
    now = int(time.time())
    header = _b64(json.dumps({"alg": _ALGORITHM, "typ": "JWT"}, separators=(",", ":")).encode())
    payload = _b64(json.dumps({"sub": str(user_id), "org": organization_id, "role": role, "ver": token_version, "iat": now, "exp": now + _TOKEN_TTL_SECONDS}, separators=(",", ":")).encode())
    signing_input = (header + "." + payload).encode("ascii")
    signature = _b64(hmac.new(_secret(), signing_input, hashlib.sha256).digest())
    return header + "." + payload + "." + signature

def decode_access_token(token: str) -> dict[str, Any]:
    try:
        header_text, payload_text, signature = token.split(".")
        header = json.loads(base64.urlsafe_b64decode(header_text + "=" * (-len(header_text) % 4)))
        payload = json.loads(base64.urlsafe_b64decode(payload_text + "=" * (-len(payload_text) % 4)))
        if header != {"alg": _ALGORITHM, "typ": "JWT"}: raise ValueError("Invalid token header")
        expected = _b64(hmac.new(_secret(), (header_text + "." + payload_text).encode("ascii"), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected): raise ValueError("Invalid token signature")
        if int(payload["exp"]) <= int(time.time()): raise ValueError("Expired token")
        if int(payload["sub"]) <= 0 or int(payload["org"]) <= 0: raise ValueError("Invalid claims")
        return payload
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Jeton invalide ou expiré", headers={"WWW-Authenticate": "Bearer"}) from exc

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(_bearer), db: Session = Depends(get_db)) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authentification requise", headers={"WWW-Authenticate": "Bearer"})
    claims = decode_access_token(credentials.credentials)
    user = db.scalar(select(User).where(User.id == int(claims["sub"]), User.is_active.is_(True)))
    if user is None or user.organization_id != int(claims["org"]) or int(claims.get("ver", 0)) != user.token_version:
        raise HTTPException(status_code=401, detail="Compte inactif ou jeton non valide", headers={"WWW-Authenticate": "Bearer"})
    membership = db.scalar(select(Membership).where(Membership.user_id == user.id, Membership.organization_id == user.organization_id, Membership.is_active.is_(True)))
    if membership is None: raise HTTPException(status_code=403, detail="Aucune adhésion active à cette organisation")
    user.current_role = membership.role
    return user

def require_roles(*roles: str):
    def dependency(user: User = Depends(get_current_user)) -> User:
        if getattr(user, "current_role", None) not in roles:
            raise HTTPException(status_code=403, detail="Permission insuffisante")
        return user
    return dependency
