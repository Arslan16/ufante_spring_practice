import httpx

from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Request, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from .config import FASTAPI_ASYNC_SESSIONMAKER, SUCCESSFUL_CODE, AUTHORIZE_SERVICE_URL
from .database_utils import SubscriptionManager
from .manager import NotificationManager, manager
from .schemas import UserContext


async def async_session_generator() -> AsyncGenerator[Any, Any]:
    "Генератор сессии с базой данных. Одна сессия на 1 запрос"
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session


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


async def get_notification_manager(
) -> AsyncGenerator[NotificationManager]:
    """Создает менеджера заявок на каждый запрос"""
    yield manager


async def authenticate_user(request: Request) -> UserContext:
    """
    Запрашивает у сервиса авторизации проверку JWT и возвращает user_id.
    Используется как зависимость в эндпоинтах сервиса заявок.
    """
    auth_service_url = f"{AUTHORIZE_SERVICE_URL}/api/check"

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(auth_service_url, cookies=request.cookies)
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Authorization service unavailable") from exc

    if resp.status_code == SUCCESSFUL_CODE:
        try:
            data = resp.json()
        except ValueError as exc:
            raise HTTPException(status_code=502, detail="Invalid response from auth service") from exc

        if data.get("ok", False) is True:
            if "id" in data and "role" in data:
                return UserContext(id=data['id'], role=data['role'])
        else:
            raise HTTPException(status_code=502, detail="Malformed response from auth service")

    try:
        error_data = resp.json()
        detail = error_data.get("detail", "Authentication failed")
    except ValueError:
        detail = "Authentication failed"

    raise HTTPException(status_code=resp.status_code, detail=detail)
