from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .config import FASTAPI_ASYNC_SESSIONMAKER
from .database_utils import SubscriptionManager
from .manager import NotificationManager, manager



async def async_session_generator() -> AsyncGenerator[Any, Any]:
    "Генератор сессии с базой данных. Одна сессия на 1 запрос"
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session


async def get_notification_manager(
) -> AsyncGenerator[NotificationManager]:
    """Создает менеджера заявок на каждый запрос"""
    yield manager


async def get_subscription_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[SubscriptionManager]:
    """Создает менеджера заявок на каждый запрос"""
    try:
        yield SubscriptionManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()
