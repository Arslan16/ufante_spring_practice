import jwt
import jwt.exceptions
from datetime import datetime, timedelta
from fastapi.exceptions import HTTPException

from .config import JWT_SECRET


def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None
) -> str:
    """
    Создает JWT токен

    Args:
        data (dict): данные которые необходимо зашифровать
        expires_delta (datetime.timedelta): Время жизни токена
    """
    to_encode = data.copy()
    expire = datetime.now() + (expires_delta or timedelta(minutes=600))
    to_encode.update({"exp": int(expire.timestamp())})
    jwt_obj = jwt.JWT()
    jwk_obj = jwt.jwk.OctetJWK(JWT_SECRET.encode())
    return jwt_obj.encode(to_encode, jwk_obj, alg="HS256")


def decode_access_token(token: str):
    """
    Дешифрует JWT токен, созданный функцией create_access_token

    Args:
        token (str): JWT токен

    Returns:
        dict: Полезная нагрузка токена

    Raises:
        HTTPException: Если токен невалидный или просроченный
    """
    try:
        # Декодируем токен с использованием того же секрета
        jwt_obj = jwt.JWT()
        jwk_obj = jwt.jwk.OctetJWK(JWT_SECRET.encode())
        payload = jwt_obj.decode(token, jwk_obj, algorithms=["HS256"])

        # Проверяем expiration time
        exp_timestamp = payload.get("exp")
        if exp_timestamp is None:
            raise jwt.exceptions.JWTException("Missing expiration time")

        # Проверяем не просрочен ли токен
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        if datetime.now() > exp_datetime:
            raise jwt.exceptions.JWTException("Token expired")

        return payload

    except jwt.exceptions.JWTException as exc:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(exc)}") from exc
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc
