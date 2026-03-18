import httpx
import json
from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import JSONResponse

from core.dependencies import authenticate_user
from core.config import SUCCESSFUL_CODE, AUTHORIZE_SERVICE_URL, PLEA_SERVICE_URL

from .config import TEMPLATES
from .utils import transfer_cookie


client_rt: APIRouter = APIRouter()
"Роутер отвечающий за выдачу HTML страниц клиенту"


@client_rt.get("/error")
async def error_page_get_handler(request: Request):
    """
    Страница с надписью "Непредвиденная ошибка"

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI)

    Returns:
        TemplateResponse: HTML-страница с пнадписью непредвиденная ошибка
    """
    return TEMPLATES.TemplateResponse(request, "error.html")


@client_rt.get("/registration")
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


@client_rt.post("/registration")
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


@client_rt.get("/login")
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


@client_rt.post("/login")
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


@client_rt.get("/")
async def index_get_handler(
    request: Request,
    user_id: int = Depends(authenticate_user)
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    В случае успеха отправляет главную html страницу клиента

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: главная HTML-страница клиента
    """
    return TEMPLATES.TemplateResponse(request, "index.html")


@client_rt.get("/plea")
async def plea_get_handler(
    request: Request,
    user_id: int = Depends(authenticate_user)
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Отправляет запрос сервису заявок на получение всего списка заявок клиента

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: часть страницы со списком заявок пользователя
    """
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{PLEA_SERVICE_URL}/api/list", cookies=request.cookies)
            pleas = resp.json()
        except httpx.RequestError as exc:
            print(exc)
            pleas = []
    return TEMPLATES.TemplateResponse(request, "plea/index.html", context={"pleas": pleas})


@client_rt.get("/newplea")
async def newplea_get_handler(
    request: Request,
    user_id: int = Depends(authenticate_user)
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Отправляет запрос сервису заявок на получение возможных типов заявок клиента

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: часть страницы с выбором типа заявки
    """
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{PLEA_SERVICE_URL}/api/types", cookies=request.cookies)
            types = resp.json()['types']
        except httpx.RequestError as exc:
            print(exc)
            types = []
    return TEMPLATES.TemplateResponse(request, "plea/newplea.html", context={"types": types})
