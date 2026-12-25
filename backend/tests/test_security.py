import os
import pytest
from app.security import create_access_token, decode_access_token, hash_password, verify_password

def test_password_hash_is_salted_and_verifiable():
    first = hash_password("Correct-Horse-Battery-42")
    second = hash_password("Correct-Horse-Battery-42")
    assert first != second
    assert verify_password("Correct-Horse-Battery-42", first)
    assert not verify_password("wrong-password", first)

def test_password_minimum_length():
    with pytest.raises(ValueError):
        hash_password("short")

def test_signed_access_token_round_trip(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "test-secret-key-with-at-least-32-characters")
    token = create_access_token(12, 4, "admin")
    claims = decode_access_token(token)
    assert claims["sub"] == "12"
    assert claims["org"] == 4

def test_token_signature_rejects_tampering(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "test-secret-key-with-at-least-32-characters")
    token = create_access_token(12, 4, "admin")
    parts = token.split(".")
    parts[2] = ("A" if parts[2][0] != "A" else "B") + parts[2][1:]
    with pytest.raises(Exception):
        decode_access_token(".".join(parts))


@pytest.mark.parametrize(
    "encoded",
    [
        "pbkdf2_sha256$99999$c2FsdA==$ZGlnaWVzdA==",
        "pbkdf2_sha256$1000001$c2FsdA==$ZGlnaWVzdA==",
        "pbkdf2_sha256$not-a-number$c2FsdA==$ZGlnaWVzdA==",
        "pbkdf2_sha256$310000$YQ==$Yg==",
        "pbkdf2_sha256$310000$%%%$%%%$",
        "unsupported$310000$c2FsdA==$ZGlnaWVzdA==",
    ],
)
def test_password_verification_rejects_malformed_or_unsafe_hashes(encoded):
    assert not verify_password("any-password", encoded)


def test_login_throttle_blocks_after_five_failures_and_can_reset():
    from app.security import login_retry_after, record_login_failure, reset_login_failures

    client_key = "test-client-throttle"
    reset_login_failures(client_key)
    try:
        assert login_retry_after(client_key) == 0
        for _ in range(5):
            record_login_failure(client_key)
        assert login_retry_after(client_key) > 0
        reset_login_failures(client_key)
        assert login_retry_after(client_key) == 0
    finally:
        reset_login_failures(client_key)
