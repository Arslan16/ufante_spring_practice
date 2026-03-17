import httpx

from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Request, Depends
from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from .database_utils import PleaManager
from .config import FASTAPI_ASYNC_SESSIONMAKER, AUTHORIZE_SERVICE_URL


async def async_session_generator() -> AsyncGenerator[Any, Any]:
    "Генератор сессии с базой данных. Одна сессия на 1 запрос"
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session


def get_plea_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> PleaManager:
    """Создает менеджера заявок на каждый запрос"""
    return PleaManager(session)


async def authenticate_user(request: Request) -> int:
    """
    Запрашивает у сервиса авторизации проверку JWT и возвращает user_id.
    Используется как зависимость в эндпоинтах сервиса заявок.
    """
    auth_service_url = f"{AUTHORIZE_SERVICE_URL}/api/check"
    cookies = request.cookies

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(auth_service_url, cookies=cookies)
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Authorization service unavailable")

    if resp.status_code == 200:
        try:
            data = resp.json()
        except ValueError:
            raise HTTPException(status_code=502, detail="Invalid response from auth service")
        
        if data.get("ok") and "id" in data:
            return data["id"]
        else:
            raise HTTPException(status_code=502, detail="Malformed response from auth service")

    try:
        error_data = resp.json()
        detail = error_data.get("detail", "Authentication failed")
    except ValueError:
        detail = "Authentication failed"
    
    raise HTTPException(status_code=resp.status_code, detail=detail)
