from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from .database_utils.plea import PleaManager
from .config import FASTAPI_ASYNC_SESSIONMAKER


async def async_session_generator() -> AsyncGenerator[Any, Any]:
    "Генератор сессии с базой данных. Одна сессия на 1 запрос"
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session


def get_plea_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> PleaManager:
    return PleaManager(session)


async def authenticate_user(request):
    """
    Запрос к сервису авторизации для получения user_id
    """
    ...
