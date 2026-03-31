import httpx
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from config import (
    TEMPLATES,
    limiter,
    RATE_LIMIT,
    PLEA_SERVICE_URL,
    NOTIFICATION_SERVICE_URL,
    SUCCESSFUL_CODE,
    NEWS_SERVICE_URL
)
from dependencies import authenticate_user
from logger import logger
from schemas import NewsId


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
    logger.info("Отправлена главная страница", logger.get_request_info(request))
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
            logger.info(
                "Получен список заявок",
                {
                    "request": logger.get_request_info(request),
                    "count": len(pleas)
                }
            )
        except Exception as exc:
            logger.error(exc, logger.get_request_info(request))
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
    Отправляет запрос сервису заявок на получение полной информации о конкретной заявке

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
                resp = await client.get(
                    f"{PLEA_SERVICE_URL}/api/statuses",
                    cookies=request.cookies
                )
                statuses: list[str] = []

                if resp.status_code == SUCCESSFUL_CODE:
                    statuses = resp.json()['statuses']

            else:
                raise ValueError("Response Result is not ok!")
        except (httpx.RequestError, KeyError, ValueError) as exc:
            logger.error(exc, {"request": logger.get_request_info(request), "data": data})
            return TEMPLATES.TemplateResponse(
                request,
                "plea/modal_error.html"
            )
    logger.info("Получена информация о заявке", {
        "request": logger.get_request_info(request),
        "data": plea, "statuses": statuses
    })
    return TEMPLATES.TemplateResponse(
        request,
        "plea/modal_save.html",
        context={
            "fields": plea.keys(),
            "data": plea,
            "statuses": statuses,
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
                logger.info("Заявка успешно сохранена", {"request": logger.get_request_info(request), "plea": data})
                return JSONResponse({"ok": True, "plea": data})
        except Exception as exc:
            logger.exception(exc, {"request": logger.get_request_info(request), "plea": data})
    return JSONResponse({"ok": False}, 500)


@administrator_rt.get("/vapid_key")
async def vapid_key_post_handler(
    request: Request
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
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
                logger.error("Ошибка при получении vapid ключа", {
                    "request": logger.get_request_info(request),
                    "status_code": resp.status_code
                })
        except Exception as exc:
            logger.exception(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, 500)


@administrator_rt.post("/subscribe")
async def subscribe_post_handler(
    request: Request
):
    async with httpx.AsyncClient() as client:
        try:
            data = await request.json()
            resp = await client.post(f"{NOTIFICATION_SERVICE_URL}/api/subscribe", json=data, cookies=request.cookies)
            if resp.status_code == SUCCESSFUL_CODE:
                logger.info("Администратор рзрешил уведомления", logger.get_request_info(request))
            else:
                logger.info(
                    "Ответ от сервиса уведомлений",
                    {
                        "json": resp.json(),
                        "request": logger.get_request_info(request),
                        "status_code": resp.status_code
                    }
                )
            return JSONResponse(resp.json(), status_code=resp.status_code)
        except Exception as exc:
            logger.exception(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, 500)


@administrator_rt.get("/news")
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


@administrator_rt.post("/news_editor")
async def news_editor_post_handler(
    request: Request,
    data: NewsId
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет фрагмент HTML страницы с редактором новости

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: фрагмент HTML страницы с редактором новости
    """
    context = {"news": {}}
    if data.id:
        async with httpx.AsyncClient() as client:
            try:
                data = await request.json()
                resp = await client.post(f"{NEWS_SERVICE_URL}/api/get_news", json=data, cookies=request.cookies)
                context = resp.json()
            except Exception as exc:
                logger.error(exc, logger.get_request_info(request))

    return TEMPLATES.TemplateResponse(
        request,
        "news/single_news_editor.html",
        context=context
    )


@administrator_rt.post("/create_news")
async def create_news_post_handler(
    request: Request
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет запрос к сервису новостей для создания новости с введенными данными

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        JSONResponse: Ответ от сервиса новостей или `{"ok":False}` в случае внутренней ошибки
    """
    async with httpx.AsyncClient() as client:
        try:
            data = await request.json()
            resp = await client.post(f"{NEWS_SERVICE_URL}/api/create", json=data, cookies=request.cookies)
            return JSONResponse(resp.json(), status_code=resp.status_code)
        except Exception as exc:
            logger.error(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, status_code=500)


@administrator_rt.post("/read_news")
async def read_news_post_handler(
    request: Request
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет фрагмент HTML страницы с модальным окном для чтения новости

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        - TemplateResponse: фрагмент HTML страницы с модальным окном для чтения новости
    """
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


@administrator_rt.post("/delete_news")
async def delete_news_post_handler(
    request: Request
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет запрос к сервису новостей для создания новости с введенными данными

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        JSONResponse: Ответ от сервиса новостей или `{"ok":False}` в случае внутренней ошибки
    """
    async with httpx.AsyncClient() as client:
        try:
            data = await request.json()
            resp = await client.post(f"{NEWS_SERVICE_URL}/api/delete", json=data, cookies=request.cookies)
            return JSONResponse(resp.json(), status_code=resp.status_code)
        except Exception as exc:
            logger.error(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, status_code=500)


@administrator_rt.post("/update_news")
async def update_news_post_handler(
    request: Request
):
    """
    Проверяет авторизацию администратора через зависимость authenticate_user
    Отправляет запрос к сервису новостей для обновления новости с введенными данными

    Args:
        request (Request): Текущий HTTP-запрос (FastAPI).

    Returns:
        JSONResponse: Ответ от сервиса новостей или `{"ok":False}` в случае внутренней ошибки
    """
    async with httpx.AsyncClient() as client:
        try:
            data = await request.json()
            print(f"update_news_post_handler {data=}")
            resp = await client.post(f"{NEWS_SERVICE_URL}/api/update", json=data, cookies=request.cookies)
            return JSONResponse(resp.json(), status_code=resp.status_code)
        except Exception as exc:
            logger.error(exc, logger.get_request_info(request))
    return JSONResponse({"ok": False}, status_code=500)
