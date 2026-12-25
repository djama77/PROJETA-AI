import os
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..auth_schemas import LoginInput, OrganizationRegister, TokenRead, UserCreate, UserRead
from ..database import get_db
from ..models import Membership, Organization, User
from ..security import (create_access_token, get_current_user, hash_password, require_roles, verify_password, login_retry_after, record_login_failure, reset_login_failures)

router = APIRouter(prefix="/auth", tags=["Authentication"])

def _token_response(user: User, role: str) -> dict:
    return {"access_token": create_access_token(user.id, user.organization_id, role, user.token_version), "token_type": "bearer", "expires_in": int(os.getenv("PROJETA_TOKEN_TTL_SECONDS", "3600")), "user": user, "role": role}

@router.post("/register-organization", response_model=TokenRead, status_code=status.HTTP_201_CREATED)
def register_organization(payload: OrganizationRegister, db: Session = Depends(get_db)):
    if os.getenv("PROJETA_ALLOW_ORG_REGISTRATION", "false").lower() != "true":
        raise HTTPException(status_code=403, detail="Création publique d'organisation désactivée")
    email = str(payload.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Cette adresse électronique est déjà utilisée")
    try:
        organization = Organization(name=payload.organization_name.strip())
        db.add(organization); db.flush()
        user = User(full_name=payload.full_name.strip(), email=email, password_hash=hash_password(payload.password.get_secret_value()), organization_id=organization.id, is_active=True)
        db.add(user); db.flush()
        db.add(Membership(user_id=user.id, organization_id=organization.id, role="admin", is_active=True))
        db.commit(); db.refresh(user)
        return _token_response(user, "admin")
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Organisation ou compte déjà existant") from exc

@router.post("/login", response_model=TokenRead)
def login(payload: LoginInput, request: Request, db: Session = Depends(get_db)):
    client_key = request.client.host if request.client else "unknown"
    retry_after = login_retry_after(client_key)
    if retry_after:
        raise HTTPException(status_code=429, detail="Trop de tentatives de connexion. Réessayez plus tard.", headers={"Retry-After": str(retry_after)})
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if user is None or not user.is_active or not verify_password(payload.password.get_secret_value(), user.password_hash):
        record_login_failure(client_key)
        raise HTTPException(status_code=401, detail="Identifiants incorrects", headers={"WWW-Authenticate": "Bearer"})
    reset_login_failures(client_key)
    membership = db.scalar(select(Membership).where(Membership.user_id == user.id, Membership.organization_id == user.organization_id, Membership.is_active.is_(True)))
    if membership is None: raise HTTPException(status_code=403, detail="Aucune adhésion active")
    return _token_response(user, membership.role)

@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Incrementing the version invalidates every previously issued access token
    # for this account, including tokens on other devices.
    user.token_version += 1
    db.commit()
    return None

@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    email = str(payload.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Cette adresse électronique est déjà utilisée")
    try:
        new_user = User(full_name=payload.full_name.strip(), email=email, password_hash=hash_password(payload.password.get_secret_value()), organization_id=user.organization_id, is_active=True)
        db.add(new_user); db.flush()
        db.add(Membership(user_id=new_user.id, organization_id=user.organization_id, role=payload.role, is_active=True))
        db.commit(); db.refresh(new_user)
        return new_user
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Compte déjà existant") from exc
