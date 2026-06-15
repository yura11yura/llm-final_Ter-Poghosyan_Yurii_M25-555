from jose import jwt, ExpiredSignatureError, JWTError
from typing import Dict, Any

from app.core.config import settings

def decode_and_validate(token: str) -> Dict[str, Any]:
    """
    Декодирует и проверяет JWT токен.

    Аргументы:
        token - JWT строка

    Возвращает:
        payload токена

    Raises:
        ValueError - если токен неверен или истёк
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_alg])
        return payload
    except ExpiredSignatureError:
        raise ValueError("Token expired")
    except JWTError:
        raise ValueError("Invalid token")