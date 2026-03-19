import httpx
from fastapi import APIRouter, Request, Depends

from core.dependencies import authenticate_user
from core.config import PLEA_SERVICE_URL

from ..config import TEMPLATES
from ..schemas import PleaType


client_rt: APIRouter = APIRouter(dependencies=[Depends(authenticate_user)])
"Роутер отвечающий за выдачу HTML страниц клиенту"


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
        except Exception as exc:
            print(exc)
            types = []
    return TEMPLATES.TemplateResponse(request, "plea/newplea.html", context={"types": types})


@client_rt.post("/plea_fields")
async def plea_fields_post_handler(
    request: Request,
    data: PleaType
):
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{PLEA_SERVICE_URL}/api/type_fields", cookies=request.cookies)
            type_fields = resp.json()['type_fields']
        except Exception as exc:
            print(exc)
            type_fields = []
    return TEMPLATES.TemplateResponse(
        request,
        "plea/fillingout.html",
        context={
            "type_fields": type_fields,
            "data": {},
            "plea_type": data.plea_type
        }
    )
