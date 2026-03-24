from datetime import timedelta

from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse

from core.config import limiter, RATE_LIMIT
from core.schemas import UserContext

from .database_utils import UsersManager
from .dependencies import get_users_manager, get_current_user
from .utils import create_access_token
from .schemas import LoginDataModel
from .models import UsersTable


api_rt = APIRouter(prefix="/api")
"Роутер отвечающий за обработку запросов для администратора"


@api_rt.post("/login")
async def login_post_hander(
    data: LoginDataModel,
    users_manager: UsersManager = Depends(get_users_manager)
):
    """
    Обработчик авторизации, если логин и пароль есть в базе создает jwt токен

    Args:
        data (LoginDataModel): данные авторизации - логин и пароль

    Returns:
        response (JSONResponse): ответ с созданным jwt токеном в cookies
    """
    if await users_manager.is_password_correct(data.login, data.password):
        user: UsersTable | None = await users_manager.get_user_by_login(data.login)
        if isinstance(user, UsersTable):
            token = create_access_token({"id": user.id, "role": user.role})
            response = JSONResponse({"ok": True})
            response.set_cookie(
                key="access_token",
                value=token,
                httponly=True,
                max_age=30 * 60, # срок действия 30 минут
                samesite="lax"
            )
            return response

    return JSONResponse({"error": "Неверный логин или пароль"}, 401)


@api_rt.post("/register")
async def register_post_handler(
    data: LoginDataModel,
    users_manager: UsersManager = Depends(get_users_manager)
):
    """
    Обработчик регистрации - создает нового пользователя с введенными данными\n

    Args:
        data (LoginDataModel): данные авторизации - логин и пароль

    Returns:
        JSONResponse:
            - `{"ok": true}` с созданным jwt токеном в cookies в случае успеха
            - `{"error": str}` Код 400 если пользователь существует
            - `{"error": str}` Код 500 если по каким то причинам пользователь не создан
    """
    if await users_manager.is_user_exists(data.login):
        return JSONResponse({"error": "Пользователь уже существует!"}, 400)
    user_id = await users_manager.create_user(data.login, data.password)
    if isinstance(user_id, int):
        token = create_access_token({"sub": user_id}, timedelta(minutes=31))
        response = JSONResponse({"ok": True})
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            max_age=30 * 60,
            samesite="lax"
        )
        return response
    return JSONResponse({"error": "Не удалось создать пользователя!"}, 500)


@api_rt.post("/check")
@limiter.limit(RATE_LIMIT)
async def check_jwt_post_handler(
    request: Request, # Необходим для мидлваря
    user: UserContext = Depends(get_current_user)
):
    """
    Обработчик регистрации

    Args:
        user_id (int): Получаются при проверке jwt токена

    Returns:
        response (JSONResponse): ответ с извлеченным user_id
    """
    return JSONResponse({"ok": True, "id": user.id, "role": user.role})
