import httpx
from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse

from core.dependencies import authenticate_user
from core.config import (
    PLEA_SERVICE_URL,
    NOTIFICATION_SERVICE_URL,
    SUCCESSFUL_CODE,
    limiter,
    RATE_LIMIT
)
from ..config import TEMPLATES


client_rt: APIRouter = APIRouter(dependencies=[Depends(authenticate_user)])
"Роутер отвечающий за обработку запросов авторизованного клиента"


@client_rt.get("/")
async def index_get_handler(
    request: Request
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    В случае успеха отправляет главную html страницу клиента

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        TemplateResponse: главная HTML-страница клиента
    """
    return TEMPLATES.TemplateResponse(request, "index.html")


@client_rt.get("/plea")
@limiter.limit(RATE_LIMIT)
async def plea_get_handler(
    request: Request
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Отправляет запрос сервису заявок на получение всего списка заявок клиента

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        TemplateResponse: часть страницы со списком заявок пользователя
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
@limiter.limit(RATE_LIMIT)
async def newplea_get_handler(
    request: Request
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Отправляет запрос сервису заявок на получение возможных типов заявок клиента

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        TemplateResponse: часть страницы с выбором типа заявки
    """
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{PLEA_SERVICE_URL}/api/types", cookies=request.cookies)
            types = resp.json()['types']
            plea_type_name: str = resp.json()['plea_type_name']
        except Exception as exc:
            print(exc)
            types = []
            plea_type_name = ""

    return TEMPLATES.TemplateResponse(
        request,
        "plea/newplea.html",
        context={
            "types": types,
            "plea_type_name": plea_type_name
        }
    )


@client_rt.post("/plea_fields")
@limiter.limit(RATE_LIMIT)
async def plea_fields_post_handler(
    request: Request
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Отправляет запрос сервису заявок на получение полей заявки

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        TemplateResponse: часть страницы с конкретными полями для заявок
    """
    data = await request.json()
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{PLEA_SERVICE_URL}/api/type_fields", cookies=request.cookies)
            type_fields = resp.json()['type_fields']
            plea_type_name = resp.json()['plea_type_name']
        except Exception as exc:
            print(exc)
            type_fields = []
    return TEMPLATES.TemplateResponse(
        request,
        "plea/fillingout.html",
        context={
            "type_fields": type_fields,
            "data": {},
            "plea_type_name": plea_type_name,
            "plea_type_value": data['plea_type_value']
        }
    )


@client_rt.post("/create_plea")
@limiter.limit(RATE_LIMIT)
async def create_plea_post_handler(
    request: Request
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Отправляет запрос сервису заявок на создание заявки по введенным данным

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        JSONResponse:
            - `{"ok": True, "data": dict}` - 200, в случае успеха возвращает введенные данные + id созданной заявки
            - `{"ok": False}` - 500, в случае если код ответа от сервиса заявок не 200 или произошла ошибка
    """
    data = await request.json()
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(f"{PLEA_SERVICE_URL}/api/create", json=data, cookies=request.cookies)
            if resp.status_code == SUCCESSFUL_CODE:
                resp_data = resp.json()
                data["id"] = resp_data["id"]
                return JSONResponse({"ok": True, "data": data})
        except Exception as exc:
            print(exc)
    return JSONResponse({"ok": False}, 500)


@client_rt.get("/vapid_key")
async def vapid_key_post_handler(
    request: Request
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Проксирует GET запрос на получаение публичного ключа и возвращает результат запроса к сервису уведомлений

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        JSONResponse:
            - `{"ok": True, "key": str}` - 200, в случае успеха возвращает введенные данные + id созданной заявки
            - `{"ok": False}` - 500, в случае если код ответа от сервиса заявок не 200 или произошла ошибка
    """
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{NOTIFICATION_SERVICE_URL}/api/vapid_key", cookies=request.cookies)
            if resp.status_code == SUCCESSFUL_CODE:
                return JSONResponse(resp.json())
        except Exception as exc:
            print(exc)
    return JSONResponse({"ok": False}, 500)


@client_rt.post("/subscribe")
async def subscribe_post_handler(
    request: Request
):
    async with httpx.AsyncClient() as client:
        try:
            data = await request.json()
            resp = await client.post(f"{NOTIFICATION_SERVICE_URL}/api/subscribe", json=data, cookies=request.cookies)
            if resp.status_code == SUCCESSFUL_CODE:
                return JSONResponse(resp.json())
        except Exception as exc:
            print(exc)
    return JSONResponse({"ok": False}, 500)


