import httpx
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from core.config import (
    limiter,
    RATE_LIMIT,
    PLEA_SERVICE_URL,
    SUCCESSFUL_CODE
)
from core.dependencies import authenticate_user
from ..config import TEMPLATES


administrator_rt: APIRouter = APIRouter(dependencies=[Depends(authenticate_user)])
"Роутер для обработки маршрутов для атворизованного администратора"


@administrator_rt.get("/")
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


@administrator_rt.get("/plea")
@limiter.limit(RATE_LIMIT)
async def plea_get_handler(
    request: Request
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет запрос сервису заявок на получение всего списка заявок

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
    return TEMPLATES.TemplateResponse(
        request,
        "plea/index.html",
        context={
            "pleas": pleas
        }
    )


@administrator_rt.post("/plea")
async def plea_post_handler(
    request: Request,
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет запрос сервису заявок на получение всего списка заявок

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: часть страницы со списком заявок пользователя
    """
    data = await request.json()
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(
                f"{PLEA_SERVICE_URL}/api/get_plea",
                headers={"Content-Type": "application/json"},
                json=data,
                cookies=request.cookies
            )
            plea: dict = resp.json()
            if "ok" in plea\
            and plea["ok"] is True\
            and "plea" in plea:
                plea = plea["plea"]
            else:
                raise ValueError("Response Result is not ok!")
        except (httpx.RequestError, KeyError, ValueError) as exc:
            print(exc)
            return TEMPLATES.TemplateResponse(
                request,
                "plea/modal_error.html"
            )
    return TEMPLATES.TemplateResponse(
        request,
        "plea/modal_save.html",
        context={
            "fields": plea.keys(),
            "data": plea,
            "row_id": data.get('id')
        }
    )


@administrator_rt.post("/save_plea")
async def save_plea_post_handler(
    request: Request
):
    """
    Перенаправляет запрос на сохранение заявки в сервис заявки

    Args:
        request (Request): Текущий http запрос

    Returns:
        JSONResponse:
            - `{"ok": True, "data": dict}` - в случае успеха возвращается та же самая карточка
            - `{"ok": False}` - Ошибка с кодом 500
    """
    data = await request.json()
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(
                f"{PLEA_SERVICE_URL}/api/update",
                headers={"Content-Type": "application/json"},
                json=data,
                cookies=request.cookies
            )
            if resp.status_code == SUCCESSFUL_CODE:
                return JSONResponse({"ok": True, "plea": data})
        except Exception as exc:
            print(exc)
    return JSONResponse({"ok": False}, 500)
