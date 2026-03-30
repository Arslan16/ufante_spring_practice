from collections.abc import Sequence
from typing import Any

from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import RowMapping

from dependencies import (
    authenticate_user,
    auto_upsert_user,
    get_plea_manager,
    get_users_manager,
)
from database_utils import PleaManager, UsersManager
from schemas import CreatePlea, PleaId, UpdatePlea, UserContext
from models import DICT_TRANSLATIONS, PleaTable
from notify import send_notification
from logger import logger


api_rt: APIRouter = APIRouter(prefix="/api", dependencies=[Depends(auto_upsert_user)])
"Роутер отвечающий за прием запросов от других сервисов"


@api_rt.get("/list")
async def get_list_pleasures(
    request: Request,
    user: UserContext = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
) -> JSONResponse:
    """
    Обрабатывает GET-запрос на получение данных заявок из базы.

    Args:
        request (Request): Текущий HTTP запрос
        user (UserContext): Информация о пользователе
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - list[dict] - список заявок
    """
    pleasures: list[dict] = []
    if user.role == "client":
        pleasures: Sequence[RowMapping] = await manager.get_list(user.id)
    elif user.role == "admin":
        pleasures: Sequence[RowMapping] = await manager.get_list()
    pleasures: list[dict] = [dict(plea) for plea in pleasures]
    logger.info(
        "Отправлен список заявок",
        {
            "request": logger.get_request_info(request),
            "user_id": user.id,
            "role": user.role,
            "count": len(pleasures)
        }
    )
    return JSONResponse(pleasures, status_code=200)


@api_rt.post("/create")
async def create_plea(
    request: Request,
    data: CreatePlea,
    user: UserContext = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager),
    users_manager: UsersManager = Depends(get_users_manager)
):
    """
    Обрабатывает POST запрос на создание заявки от пользователя

    Args:
        request (Request): Текущий HTTP запрос
        plea_info (CreatePlea): Информация о заявке
        user (UserContext): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками
        users_manager (UsersManager): Менеджер для управления пользователями

    Returns:
        JSONResponse:
            - {"ok": True, "id": int} - в случае успеха  иначе {"ok": False}
    """
    pleasure_type_id: int | None = await manager.get_plea_type_id_by_name(data.type)
    pleasure_status_id: int | None = await manager.get_status_id(manager.DEFAULT_PLEA_STATUS)
    plea_id: int | None = await manager.create_plea(
        user.id,
        pleasure_type_id,
        pleasure_status_id,
        data.text,
        data.adress
    )
    if isinstance(plea_id, int):
        logger.info(
            "Заявка успешно создана!",
            {
                "request": logger.get_request_info(request),
                "user_id": user.id,
                "role": user.role,
                "plea_id": plea_id
            }
        )
        recipients: list[int] = await users_manager.get_user_ids_by_status(UserContext.UserStatuses.admin)
        await send_notification(
            recipients,
            title="Новая заявка!",
            body="Клиент создал новую заявку! Обновите страницу",
            url="/",
            cookies=request.cookies
        )
        return JSONResponse({"ok": True, "id": plea_id})
    return JSONResponse({"ok": False}, 500)


@api_rt.get("/types")
async def types_get_handler(
    request: Request,
    user: UserContext = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает GET запрос на получение возможных типов заявок (Сантехник, электрик и тд.)

    Args:
        request (Request): Текущий HTTP запрос
        user (UserContext): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - {"types": list[str]} - список возможных типов
    """
    plea_types: list[str] = await manager.get_plea_types()
    logger.info(
        "Отправлен список возможных типов заявок",
        {
            "request": logger.get_request_info(request),
            "user_id": user.id,
            "role": user.role,
            "count": len(plea_types)
        }
    )
    return JSONResponse({"types": list(plea_types), "plea_type_name": DICT_TRANSLATIONS[PleaTable.plea_type.name]})


@api_rt.get("/type_fields")
async def type_fields_get_handler(
    request: Request,
    user: UserContext = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает GET запрос на получение полей, необходимых для заполнения на конкретный тип заявки

    Args:
        request (Request): Текущий HTTP запрос
        user (UserContext): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - {"types": list[str]} - список возможных типов
    """
    type_fields: list[str] = manager.get_plea_type_fields()
    logger.info(
        "Отправлены поля для заполнения заявки",
        {
            "request": logger.get_request_info(request),
            "user_id": user.id,
            "role": user.role,
            "count": len(type_fields)
        }
    )
    return JSONResponse(
        {
            "type_fields": type_fields,
            "plea_type_name": DICT_TRANSLATIONS[PleaTable.plea_type.name]
        },
        status_code=200
    )


@api_rt.post("/get_plea")
async def get_plea_post_handler(
    request: Request,
    data: PleaId,
    user: UserContext = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает POST запрос на получение заявки по ее ID

    Args:
        request (Request): Текущий HTTP запрос
        data (PleaId): Pydantic модель содержащая ID записи
        user (UserContext): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - {"ok": True, "plea": dict} - в случае успеха  иначе {"ok": False, "error": str}
    """
    log_payload: dict[str, Any] = {
        "request": logger.get_request_info(request),
        "user_id": user.id,
        "role": user.role,
        "plea_id": data.id
    }
    if user.role != UserContext.UserStatuses.admin.value:
        logger.error(
            "Ошибка доступа при получении информации о заявке! Пользователь не является администратором!",
            log_payload
        )
        return JSONResponse({"ok": False, "error": "Not Allowed"}, status_code=403)

    plea: RowMapping = await manager.get_plea_by_id(data.id)
    if plea is None:
        logger.info("Заявка не найдена!", log_payload)
        return JSONResponse({"ok": False, "error": "Not Found"}, status_code=404)
    translated_plea: dict = {DICT_TRANSLATIONS[key]: plea[key] for key in plea}
    logger.info("Информация о заявке отправлена!", log_payload)
    return JSONResponse({"ok": True, "plea": translated_plea}, status_code=200)


@api_rt.post("/update")
async def update_post_handler(
    request: Request,
    data: UpdatePlea,
    user: UserContext = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает POST запрос на обновление заявки по ее ID

    Args:
        request (Request): Текущий HTTP запрос
        data (UpdatePlea): Pydantic модель содержащая ID записи и данные для обновления
        user (int): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - {"ok": True | False} - результат запроса.
            - {"ok": False, "error": "Not Allowed"} если операция для этого пользователя не доступна
    """
    log_payload: dict[str, Any] = {
        "request": logger.get_request_info(request),
        "user_id": user.id,
        "role": user.role,
        "plea_id": data.id
    }
    if user.role != UserContext.UserStatuses.admin.value:
        logger.error(
            "Ошибка доступа при получении информации о заявке! Пользователь не является администратором!",
            log_payload
        )
        return JSONResponse({"ok": False, "error": "Not Allowed"}, status_code=403)
    pleasure_type_id: int | None = await manager.get_plea_type_id_by_name(data.plea_type)
    pleasure_status_id: int | None = await manager.get_status_id(data.status)
    result: bool = await manager.update_plea(
        plea_id=data.id,
        plea_type_id=pleasure_type_id,
        plea_status_id=pleasure_status_id,
        text=data.text,
        adress=data.adress
    )
    await send_notification(
        recipients=[int(data.user_id)] if data.user_id.isdigit() else [],
        title="Ваша заявка изменена!",
        body="Обновите страницу чтобы увидеть изменения",
        url="/",
        cookies=request.cookies
    )
    if result is True:
        logger.info(
            "Заявка успешно обновлена!",
            log_payload
        )
    return JSONResponse({"ok": result})


@api_rt.get("/statuses")
async def statuses_get_handler(
    request: Request,
    user: UserContext = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает GET-запрос на получение списка возможных статусов заявок

    Args:
        user (int): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - `{"statuses": list[dict]}` - список возможных статусов заявок
            - `{"ok": False, "error": str}` - 403 если пользователь не админ
    """
    log_payload: dict[str, Any] = {
        "request": logger.get_request_info(request),
        "user_id": user.id,
        "role": user.role
    }
    if user.role != UserContext.UserStatuses.admin.value:
        logger.error(
            "Ошибка доступа при получении информации о заявке! Пользователь не является администратором!",
            log_payload
        )
        return JSONResponse({"ok": False, "error": "Not Allowed"}, status_code=403)
    statuses: list[str] = await manager.get_avalaible_statuses()
    log_payload["count"] = len(statuses)
    logger.info(
        "Отправлены возможные статусы заявок",
        log_payload
    )
    return JSONResponse({"statuses": statuses})
