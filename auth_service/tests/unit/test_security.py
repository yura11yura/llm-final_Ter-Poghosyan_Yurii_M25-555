import pytest
from jose import ExpiredSignatureError, JWTError
from datetime import datetime, timedelta, timezone

from app.core.security import hash_password, verify_password, create_access_token, decode_token
from app.core.config import settings

def test_hash_password():
    password = "secret123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)

def test_create_access_token():
    token = create_access_token("1", "user")
    payload = decode_token(token)
    assert payload["sub"] == "1"
    assert payload["role"] == "user"
    assert "exp" in payload
    assert "iat" in payload

def test_decode_token_expired():
    settings.access_token_expire_minutes = -1
    token = create_access_token("1", "user")
    settings.access_token_expire_minutes = 60
    with pytest.raises(ExpiredSignatureError):
        decode_token(token)

def test_decode_token_invalid():
    with pytest.raises(JWTError):
        decode_token("invalid.token.string")