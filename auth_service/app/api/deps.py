from typing import AsyncGenerator

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import ExpiredSignatureError, JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.repositories.users import UsersRepository
from app.usecases.auth import AuthUseCase
from app.core.security import decode_token
from app.core.exceptions import InvalidTokenError, TokenExpiredError, UserNotFoundError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Создает сессию БД."""
    async with AsyncSessionLocal() as session:
        yield session

async def get_users_repo(db: AsyncSession = Depends(get_db)) -> UsersRepository:
    """Возвращает репозиторий пользователя."""
    return UsersRepository(db)

async def get_auth_usecase(
    users_repo: UsersRepository = Depends(get_users_repo)
) -> AuthUseCase:
    """Возвращает usecase аутентификации."""
    return AuthUseCase(users_repo)

async def get_current_user_id(
    token: str = Depends(oauth2_scheme),
    users_repo: UsersRepository = Depends(get_users_repo)
) -> int:
    """Возвращает id текущего пользователя по токену jwt."""
    try:
        payload = decode_token(token)
        user_id_str = payload.get("sub")
        if user_id_str is None:
            raise InvalidTokenError()
        user_id = int(user_id_str)
    except ExpiredSignatureError:
        raise TokenExpiredError()
    except (JWTError, ValueError):
        raise InvalidTokenError()

    user = await users_repo.get_by_id(user_id)
    if user is None:
        raise UserNotFoundError()

    return user_id