import httpx
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException

from ..utils import transfer_cookie
from ..config import TEMPLATES, AUTHORIZE_SERVICE_URL, SUCCESSFUL_CODE
from ..logger import logger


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
    logger.info("Отправлена страница входа", data=logger.get_request_info(request))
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
    async with httpx.AsyncClient() as client:
        try:
            auth_response: httpx.Response = await client.post(
                f"{AUTHORIZE_SERVICE_URL}/api/login",
                headers={"Content-Type": "application/json"},
                cookies=request.cookies,
                json=await request.json()
            )
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Authorization service unavailable") from exc

    if auth_response.status_code == SUCCESSFUL_CODE:
        logger.info("Авторизация успешна!", logger.get_request_info(request))
        return transfer_cookie(auth_response, TEMPLATES.TemplateResponse(request, "index.html"))
    else:
        logger.error("Авторизация провалена!", logger.get_request_info(request))
        return JSONResponse(content={"error": "Неверный логин или пароль"}, status_code=401)
