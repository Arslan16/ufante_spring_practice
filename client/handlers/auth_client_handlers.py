import httpx
from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse

from core.dependencies import authenticate_user
from core.config import PLEA_SERVICE_URL, SUCCESSFUL_CODE

from core.config import limiter, RATE_LIMIT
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
        - TemplateResponse: главная HTML-страница клиента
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
        - TemplateResponse: часть страницы с выбором типа заявки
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
    data = await request.json()
    print(f"create_plea_post_handler {data=}")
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
