import jwt
import jwt.exceptions

from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Request, Depends
from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession


from .config import FASTAPI_ASYNC_SESSIONMAKER
from .database_utils import UsersManager
from .schemas import UserContext
from .logger import logger
from .utils import decode_access_token


def get_current_user(request: Request) -> UserContext | HTTPException:
    """
    Получает id текущего пользователя из JWT токена в cookie
    """
    token = request.cookies.get("access_token")
    if not token:
        logger.error("Авторизационный токен не обнаружен!", data=logger.get_request_info(request))
        raise HTTPException(
            status_code=400,
            detail="Missing token"
        )

    try:
        payload = decode_access_token(token)
        user_id = payload.get("id")
        user_role = payload.get("role")
        if user_id is None or user_role is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )
        logger.info(
            "Проверка авторизации успешна!",
            data={
                "request": logger.get_request_info(request),
                "user_id": user_id,
                "role": user_role
            }
        )
        return UserContext(id=user_id, role=user_role)
    except jwt.exceptions.JWTException as exc:
        logger.exception(exc, logger.get_request_info(request))
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        ) from exc


async def async_session_generator() -> AsyncGenerator[Any, Any]:
    "Генератор сессии с базой данных. Одна сессия на 1 запрос"
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session


async def get_users_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[UsersManager, None]:
    manager = UsersManager(session)
    try:
        yield manager
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()
