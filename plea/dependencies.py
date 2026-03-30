import httpx

from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Depends, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from config import FASTAPI_ASYNC_SESSIONMAKER, AUTHORIZE_SERVICE_URL, SUCCESSFUL_CODE
from database_utils import PleaManager, UsersManager
from schemas import UserContext
from logger import logger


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
) -> AsyncGenerator[UsersManager]:
    """Создает менеджера заявок на каждый запрос"""
    try:
        yield UsersManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()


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


async def auto_upsert_user(
    request: Request,
    user: UserContext = Depends(authenticate_user),
    users_manager: UsersManager = Depends(get_users_manager)
):
    try:
        await users_manager.upsert_user(user.id, user.role)
    except Exception as exc:
        logger.exception(
            exc,
            {
                "request": logger.get_request_info(request),
                "user_id": user.id,
                "role": user.role
            }
        )
