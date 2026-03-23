import httpx
import json
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException

from core.config import AUTHORIZE_SERVICE_URL, SUCCESSFUL_CODE
from core.utils import transfer_cookie
from ..config import TEMPLATES


unauth_administrator_rt: APIRouter = APIRouter()
"Роутер для обработки маршрутов неавторизованного администратора"


@unauth_administrator_rt.get("/error")
async def error_page_get_handler(request: Request):
    """
    Страница с надписью "Непредвиденная ошибка"

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI)

    Returns:
        TemplateResponse: HTML-страница с пнадписью непредвиденная ошибка
    """
    return TEMPLATES.TemplateResponse(request, "error.html")


@unauth_administrator_rt.get("/registration")
async def register_get_handler(
    request: Request
):
    """
    Обрабатывает GET-запрос на страницу регистрации и возможностью перейти к входу если есть аккаунт.

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        TemplateResponse: HTML-страница с полями ввода логина и пароля, для регистрации
    """
    return TEMPLATES.TemplateResponse(request, "registration.html")


@unauth_administrator_rt.post("/registration")
async def register_post_handler(request: Request):
    """
    Обрабатывает POST-запрос на страницу регистрации и перенаправляет запрос к сервису авторизации
    Если сервис авторизации прислал id, то регистрация считается успешной и клиент перенаправляется на главную страницу

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: главная HTML-страница клиента
        - JSONResponse `{"error": str}` с кодом 401
    """
    auth_service_url = f"{AUTHORIZE_SERVICE_URL}/api/register"
    cookies = request.cookies
    data = await request.json()
    async with httpx.AsyncClient() as client:
        try:
            auth_response: httpx.Response = await client.post(
                auth_service_url,
                headers={"Content-Type": "application/json"},
                cookies=cookies,
                data=json.dumps(data)
            )
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Authorization service unavailable") from exc

    if auth_response.status_code == SUCCESSFUL_CODE:
        return transfer_cookie(auth_response, TEMPLATES.TemplateResponse(request, "index.html"))
    else:
        return JSONResponse(content={"error": "Неверный логин или пароль"}, status_code=401)


@unauth_administrator_rt.get("/login")
async def login_get_handler(
    request: Request
):
    """
    Обрабатывает GET-запрос на страницу входа и возможностью перейти к регистрации.

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        TemplateResponse: HTML-страница с полями ввода логина и пароля, для авторизации
    """
    return TEMPLATES.TemplateResponse(request, "login.html")


@unauth_administrator_rt.post("/login")
async def login_post_handler(request: Request):
    """
    Обрабатывает POST-запрос на страницу входа и перенаправляет запрос к сервису авторизации
    Если сервис авторизации прислал id, то регистрация считается успешной и клиент перенаправляется на главную страницу

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: главная HTML-страница клиента
        - JSONResponse `{"error": str}` с кодом 401
    """
    auth_service_url = f"{AUTHORIZE_SERVICE_URL}/api/login"
    cookies = request.cookies
    data = await request.json()
    async with httpx.AsyncClient() as client:
        try:
            auth_response: httpx.Response = await client.post(
                auth_service_url,
                headers={"Content-Type": "application/json"},
                cookies=cookies,
                data=json.dumps(data)
            )
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Authorization service unavailable") from exc

    if auth_response.status_code == SUCCESSFUL_CODE:
        return transfer_cookie(auth_response, TEMPLATES.TemplateResponse(request, "index.html"))
    else:
        return JSONResponse(content={"error": "Неверный логин или пароль"}, status_code=401)
