from collections.abc import Sequence
from typing import Any

from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import RowMapping

from dependencies import (
    authenticate_user,
    auto_upsert_user,
    get_news_manager,
    get_users_manager,
)
from database_utils import NewsManager, UsersManager
from schemas import CreateNews, UpdateNews, NewsId, UserContext
from notify import send_notification
from logger import logger


api_rt: APIRouter = APIRouter(prefix="/api", dependencies=[Depends(auto_upsert_user)])
"Роутер отвечающий за прием запросов от других сервисов"


@api_rt.get("/list")
async def get_list_news(
    request: Request,
    user: UserContext = Depends(authenticate_user),
    manager: NewsManager = Depends(get_news_manager)
) -> JSONResponse:
    """
    Обрабатывает GET-запрос на получение новостей из базы.

    Args:
        request (Request): Текущий HTTP запрос
        user (UserContext): Информация о пользователе
        manager (NewsManager): Менеджер для управления новостями

    Returns:
        JSONResponse:
            - list[dict] - список новостей
    """
    news: Sequence[RowMapping] = await manager.get_list()
    news: list[dict] = [dict(new) for new in news]
    logger.info(
        "Отправлен список новостей",
        {
            "request": logger.get_request_info(request),
            "user_id": user.id,
            "role": user.role,
            "count": len(news)
        }
    )
    return JSONResponse(news, status_code=200)


@api_rt.post("/create")
async def create_news(
    request: Request,
    data: CreateNews,
    user: UserContext = Depends(authenticate_user),
    manager: NewsManager = Depends(get_news_manager),
    users_manager: UsersManager = Depends(get_users_manager)
):
    """
    Обрабатывает POST запрос на создание новости от админа

    Args:
        request (Request): Текущий HTTP запрос
        plea_info (CreatePlea): Информация о заявке
        user (UserContext): проверка авторизации у сервиса авторизации.
        manager (NewsManager): Менеджер для управления новостями
        users_manager (UsersManager): Менеджер для управления пользователями

    Returns:
        JSONResponse:
            - {"ok": True, "id": int} - в случае успеха  иначе {"ok": False}
    """
    news_id: int | None = await manager.create_news(
        user_id=user.id,
        title=data.title,
        preview=data.preview,
        text=data.text
    )
    if isinstance(news_id, int):
        logger.info(
            "Новость успешно создана!",
            {
                "request": logger.get_request_info(request),
                "user_id": user.id,
                "role": user.role,
                "news_id": news_id
            }
        )
        recipients: list[int] = await users_manager.get_user_ids_by_status(UserContext.UserStatuses.client)
        await send_notification(
            recipients,
            title=data.title,
            body=data.preview,
            url="/",
            cookies=request.cookies
        )
        return JSONResponse({"ok": True, "id": news_id})
    return JSONResponse({"ok": False}, 500)


@api_rt.post("/get_news")
async def get_news_post_handler(
    request: Request,
    data: NewsId,
    user: UserContext = Depends(authenticate_user),
    manager: NewsManager = Depends(get_news_manager)
):
    """
    Обрабатывает POST запрос на получение новости по ее ID

    Args:
        request (Request): Текущий HTTP запрос
        data (NewsId): Pydantic модель содержащая ID новости
        user (UserContext): проверка авторизации у сервиса авторизации.
        manager (NewsManager): Менеджер для управления новостями

    Returns:
        JSONResponse:
            - {"ok": True, "news": dict} - в случае успеха  иначе {"ok": False, "error": str}
    """
    log_payload: dict[str, Any] = {
        "request": logger.get_request_info(request),
        "user_id": user.id,
        "role": user.role,
        "news_id": data.id
    }
    news: RowMapping | None = await manager.get_news_by_id(data.id)
    if news is None:
        logger.info("Новость не найдена!", log_payload)
        return JSONResponse({"ok": False, "error": "Not Found"}, status_code=404)
    logger.info("Новость отправлена!", log_payload)
    return JSONResponse({"ok": True, "news": dict(news)}, status_code=200)
