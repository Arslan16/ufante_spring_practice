from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.dependencies import authenticate_user
from core.schemas import UserContext
from .database_utils import PleaManager, UsersManager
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


async def get_users_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[PleaManager]:
    """Создает менеджера заявок на каждый запрос"""
    try:
        yield UsersManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()


async def auto_upsert_user(
    user: UserContext = Depends(authenticate_user),
    users_manager: UsersManager = Depends(get_users_manager)
):
    try:
        await users_manager.upsert_user(user.id, user.role)
    except Exception as exc:
        print(exc)
