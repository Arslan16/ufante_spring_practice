from collections.abc import Sequence

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import RowMapping

from core.dependencies import authenticate_user
from core.schemas import User

from .dependencies import get_plea_manager
from .database_utils import PleaManager
from .schemas import CreatePlea, PleaId
from .models import DICT_TRANSLATIONS, PleaTable


api_rt: APIRouter = APIRouter(prefix="/api", dependencies=[Depends(authenticate_user)])
"Роутер отвечающий за прием запросов от других сервисов"


@api_rt.get("/list")
async def get_list_pleasures(
    user: User = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
) -> JSONResponse:
    """
    Обрабатывает GET-запрос на получение данных заявок из базы.

    Функция:

    Args:
        user_id (int): проверка авторизации у сервиса авторизации.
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
    return JSONResponse([dict(plea) for plea in pleasures], status_code=200)


@api_rt.post("/create")
async def create_plea(
    data: CreatePlea,
    user: User = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает POST запрос на создание заявки от пользователя

    Args:
        plea_info (CreatePlea): Информация о заявке
        user_id (int): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - {"ok": True, "id": int} - в случае успеха  иначе {"ok": False}
    """
    pleasure_type_id: int | None = await manager.get_plea_type_id_by_name(data.type)
    pleasure_status_id: int | None = await manager.get_status_id("Отправлено") # Хардкод тк неизвестны возможные статусы
    plea_id: int | None = await manager.create_plea(
        user.id,
        pleasure_type_id,
        pleasure_status_id,
        data.text,
        data.adress
    )
    if isinstance(plea_id, int):
        return JSONResponse({"ok": True, "id": plea_id})
    return JSONResponse({"ok": False}, 500)


@api_rt.get("/types")
async def types_get_handler(
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает GET запрос на получение возможных типов заявок (Сантехник, электрик и тд.)

    Args:
        user_id (int): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками

    Returns:
        JSONResponse:
            - {"types": list[str]} - список возможных типов
    """
    plea_types: list[str] = await manager.get_plea_types()
    return JSONResponse({"types": list(plea_types), "plea_type_name": DICT_TRANSLATIONS[PleaTable.plea_type.name]})


@api_rt.get("/type_fields")
async def type_fields_get_handler(
    manager: PleaManager = Depends(get_plea_manager)
):
    """
    Обрабатывает GET запрос на получение полей, необходимых для заполнения на конкретный тип заявки

    Args:
        user_id (int): проверка авторизации у сервиса авторизации.
        manager (PleaManager): Менеджер для управления заявками
    Returns:
        JSONResponse:
            - {"types": list[str]} - список возможных типов
    """
    type_fields: list[str] = manager.get_plea_type_fields()
    return JSONResponse(
        {
            "type_fields": type_fields,
            "plea_type_name": DICT_TRANSLATIONS[PleaTable.plea_type.name]
        },
        status_code=200
    )


@api_rt.post("/get_plea")
async def get_plea_post_handler(
    data: PleaId,
    user: User = Depends(authenticate_user),
    manager: PleaManager = Depends(get_plea_manager)
):
    if user.role != User.UserStatuses.admin:
        return JSONResponse({"ok": False, "error": "Not Allowed"})

    plea: RowMapping = await manager.get_plea_by_id(data.id)
    if plea is None:
        return JSONResponse({"ok": False, "error": "Not Found"})
    return JSONResponse({"ok": True, "plea": dict(plea)})
