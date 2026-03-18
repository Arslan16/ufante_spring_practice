from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .database_utils import PleaManager
from .config import FASTAPI_ASYNC_SESSIONMAKER


async def async_session_generator() -> AsyncGenerator[Any, Any]:
    "Генератор сессии с базой данных. Одна сессия на 1 запрос"
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session


async def get_plea_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[PleaManager]:
    """Создает менеджера заявок на каждый запрос"""
    try:
        yield PleaManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()
