import pytest
from jose import jwt
from app.core.config import settings
from app.core.jwt import decode_and_validate

def test_decode_valid_token():
    token = jwt.encode({"sub": "123", "role": "user"}, settings.jwt_secret, algorithm=settings.jwt_alg)
    payload = decode_and_validate(token)
    assert payload["sub"] == "123"

def test_decode_invalid_token():
    with pytest.raises(ValueError, match="Invalid token"):
        decode_and_validate("invalid.token.string")

def test_decode_expired_token():
    from datetime import datetime, timedelta
    expire = datetime.utcnow() - timedelta(minutes=1)
    payload = {"sub": "123", "exp": expire}
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_alg)
    with pytest.raises(ValueError, match="Token expired"):
        decode_and_validate(token)