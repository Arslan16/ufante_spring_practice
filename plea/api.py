from collections.abc import Sequence

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import RowMapping

from core.dependencies import authenticate_user

from .dependencies import get_plea_manager
from .database_utils import PleaManager
from .schemas import CreatePlea
from .models import DICT_TRANSLATIONS, PleaTable


api_rt: APIRouter = APIRouter(prefix="/api")
"Роутер отвечающий за прием запросов от других сервисов"


@api_rt.get("/list")
async def get_list_pleasures(
    user_id: int = Depends(authenticate_user),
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
    pleasures: Sequence[RowMapping] = await manager.get_list(user_id)
    return JSONResponse([dict(plea) for plea in pleasures], status_code=200)


@api_rt.post("/create")
async def create_plea(
    data: CreatePlea,
    user_id: int = Depends(authenticate_user),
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
    pleasure_status_id: int | None = await manager.get_status_id("Отправлено") # Хардкод, ибо неизвестны возможные статусы
    plea_id: int | None = await manager.create_plea(
        user_id,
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
    user_id: int = Depends(authenticate_user),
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
    user_id: int = Depends(authenticate_user),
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
