import httpx

from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse

from config import (
    TEMPLATES,
    PLEA_SERVICE_URL,
    NOTIFICATION_SERVICE_URL,
    NEWS_SERVICE_URL,
    SUCCESSFUL_CODE,
    limiter,
    RATE_LIMIT
)
from dependencies import authenticate_user
from logger import logger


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
    logger.info("Отправлена главная страница", logger.get_request_info(request))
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
            logger.info(
                "Получен список заявок",
                {
                    "request": logger.get_request_info(request),
                    "last_3_items": pleas[:-3]
                }
            )
        except httpx.RequestError as exc:
            logger.exception(exc, logger.get_request_info(request))
            pleas = []
    return TEMPLATES.TemplateResponse(request, "plea/index.html", context={"pleas": pleas})


@client_rt.get("/types")
@limiter.limit(RATE_LIMIT)
async def types_get_handler(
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
            logger.info(
                "Получены возможные типы заявок",
                {
                    "request": logger.get_request_info(request),
                    "last_3_items": types[:-3],
                    "plea_type_name": plea_type_name
                }
            )
        except Exception as exc:
            logger.exception(exc, logger.get_request_info(request))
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
            logger.info(
                "Получены поля заявки для заполнения",
                {
                    "request": logger.get_request_info(request),
                    "type_fields": type_fields,
                    "plea_type_name": plea_type_name
                }
            )
        except Exception as exc:
            logger.exception(exc, logger.get_request_info(request))
            type_fields = []
            plea_type_name = ""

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
            logger.info(
                "Запрос на создание заявки (Перед отправкой)",
                {
                    "request": logger.get_request_info(request),
                    "data": data
                }
            )
            resp = await client.post(f"{PLEA_SERVICE_URL}/api/create", json=data, cookies=request.cookies)
            if resp.status_code == SUCCESSFUL_CODE:
                resp_data = resp.json()
                data["id"] = resp_data["id"]
                logger.info(
                    "Заявка создана!",
                    {
                        "request": logger.get_request_info(request),
                        "sended_data": data,
                        "recieved_data": resp_data
                    }
                )
                return JSONResponse({"ok": True, "data": data})
            else:
                logger.error(
                    "Ошибка при создании заявки",
                    {
                        "request": logger.get_request_info(request),
                        "response_code": resp.status_code,
                        "sended_data": data,
                    }
                )
        except Exception as exc:
            logger.exception(
                exc,
                {
                    "request": logger.get_request_info(request),
                    "sended_data": data
                }
        )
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
                logger.info("Получен vapid ключ", logger.get_request_info(request))
                return JSONResponse(resp.json())
            else:
                logger.error(
                    "Ошибка при получении vapid ключа",
                    {
                        "request": logger.get_request_info(request),
                        "response_code": resp.status_code
                    }
                )
        except Exception as exc:
            logger.exception(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, 500)


@client_rt.post("/subscribe")
async def subscribe_post_handler(
    request: Request
):
    """
    Проверяет авторизацию клиента через зависимость authenticate_user
    Отправляет сервису уведомлений информацию о подписке, в случае когда пользователь согласился на уведомления

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        JSONResponse:
            - `{"ok": True}` - 200, в случае успеха
            - `{"ok": False}` - 409 когда подписка с таким endpoint уже существует
            - `{"ok": False}` - 500, в случае если код ответа от сервиса заявок не 200 или произошла ошибка
    """
    async with httpx.AsyncClient() as client:
        try:
            data = await request.json()
            resp = await client.post(f"{NOTIFICATION_SERVICE_URL}/api/subscribe", json=data, cookies=request.cookies)
            if resp.status_code == SUCCESSFUL_CODE:
                resp_data = resp.json()
                logger.info(
                    "Пользователь успешно подписан",
                    {
                        "request": logger.get_request_info(request),
                        "recieved_data": resp_data
                    }
                )
                return JSONResponse(resp_data)
            else:
                logger.error(
                    "Ошибка при получении ответа от сервиса уведомлений",
                    {
                        "request": logger.get_request_info(request),
                        "response_code": resp.status_code
                    }
                )
        except Exception as exc:
            logger.exception(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, 500)


@client_rt.get("/news")
@limiter.limit(RATE_LIMIT)
async def news_get_handler(
    request: Request
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет запрос сервису новостей на получение всего списка новостей

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: часть страницы со списком новостей пользователя
    """
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{NEWS_SERVICE_URL}/api/list", cookies=request.cookies)
            news = resp.json()
            logger.info(
                "Получен список новостей",
                {
                    "request": logger.get_request_info(request),
                    "count": len(news)
                }
            )
        except Exception as exc:
            logger.error(exc, logger.get_request_info(request))
            news = []
    return TEMPLATES.TemplateResponse(
        request,
        "news/index.html",
        context={
            "news": news
        }
    )

@client_rt.post("/read_news")
async def read_news_post_handler(
    request: Request
):
    async with httpx.AsyncClient() as client:
        try:
            data = await request.json()
            resp = await client.post(f"{NEWS_SERVICE_URL}/api/get_news", json=data, cookies=request.cookies)
            resp_data = resp.json()
            logger._logger.debug(f" {logger.service_name} read_news_post_handler {resp_data=}")
            return TEMPLATES.TemplateResponse(
                request,
                "news/news_reader.html",
                resp_data
            )
        except Exception as exc:
            logger.error(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, status_code=500)

