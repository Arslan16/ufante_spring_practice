import httpx
import json
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException

from utils import transfer_cookie
from config import TEMPLATES, AUTHORIZE_SERVICE_URL, SUCCESSFUL_CODE
from logger import logger
from schemas import Registration


unauth_client_rt: APIRouter = APIRouter()
"Роутер для обработки маршрутов неавторизованного клиента"


@unauth_client_rt.get("/error")
async def error_page_get_handler(request: Request):
    """
    Страница с надписью "Непредвиденная ошибка"

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI)

    Returns:
        TemplateResponse: HTML-страница с пнадписью непредвиденная ошибка
    """
    logger.info("Отправлена страница ошибки", {logger.get_request_info(request)})
    return TEMPLATES.TemplateResponse(request, "error.html")


@unauth_client_rt.get("/registration")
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
    logger.info("Отправлена страница регистрации", {logger.get_request_info(request)})
    return TEMPLATES.TemplateResponse(request, "registration.html")


@unauth_client_rt.post("/registration")
async def register_post_handler(
    request: Request,
    data: Registration
):
    """
    Обрабатывает POST-запрос на страницу регистрации и перенаправляет запрос к сервису авторизации
    Если сервис авторизации прислал id, то регистрация считается успешной и клиент перенаправляется на главную страницу

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: главная HTML-страница клиента
        - JSONResponse `{"error": str}` с кодом 401
    """
    async with httpx.AsyncClient() as client:
        try:
            auth_response: httpx.Response = await client.post(
                f"{AUTHORIZE_SERVICE_URL}/api/register",
                headers={"Content-Type": "application/json"},
                cookies=request.cookies,
                json=data.model_dump_json()
            )
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Authorization service unavailable") from exc

    if auth_response.status_code == SUCCESSFUL_CODE:
        logger.info(
            "Регистрация прошла успешно!",
            {
                "request": logger.get_request_info(request),
                "login": data.login
            }
        )
        return transfer_cookie(auth_response, TEMPLATES.TemplateResponse(request, "index.html"))
    else:
        logger.error(
            "Регистрация не удалась",
            {
                "request": logger.get_request_info(request),
                "response_code": auth_response.status_code
            }
        )
        return JSONResponse(content={"error": "Регистрация не удалась"}, status_code=401)


@unauth_client_rt.get("/login")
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
    logger.info("Отправлена страница входа", logger.get_request_info(request))
    return TEMPLATES.TemplateResponse(request, "login.html")


@unauth_client_rt.post("/login")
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
        logger.info("Авторизация успешна!", logger.get_request_info(request))
        return transfer_cookie(auth_response, TEMPLATES.TemplateResponse(request, "index.html"))
    else:
        logger.error("Авторизация провалена!", logger.get_request_info(request))
        return JSONResponse(content={"error": "Неверный логин или пароль"}, status_code=401)
