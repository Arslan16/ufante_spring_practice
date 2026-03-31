import httpx

from fastapi import Request
from fastapi.exceptions import HTTPException

from config import AUTHORIZE_SERVICE_URL, SUCCESSFUL_CODE
from schemas import UserContext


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
                if data["role"] != UserContext.UserStatuses.client.value:
                    raise HTTPException(status_code=403, detail="Not Allowed")
                return UserContext(id=data['id'], role=data['role'])
        else:
            raise HTTPException(status_code=502, detail="Malformed response from auth service")

    try:
        error_data = resp.json()
        detail = error_data.get("detail", "Authentication failed")
    except ValueError:
        detail = "Authentication failed"

    raise HTTPException(status_code=resp.status_code, detail=detail)
