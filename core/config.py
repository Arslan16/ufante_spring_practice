import os

from slowapi import Limiter
from slowapi.util import get_remote_address


AUTHORIZE_SERVICE_URL: str = os.getenv("AUTHORIZE_SERVICE_URL", "http://authorize_app:8100")
"Адрес сервиса авторизации для провекри jwt"

PLEA_SERVICE_URL: str = os.getenv("PLEA_SERVICE_URL", "http://plea_app:8000")
"Адрес сервиса заявок"

NOTIFICATION_SERVICE_URL: str = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification_app:8400")
"Адрес сервиса уведомлений"

SUCCESSFUL_CODE: int = 200
"Код успешного ответа по HTTP"

limiter: Limiter = Limiter(key_func=get_remote_address)
"""Ограничитель запросов для FastAPI для предотварщения спама и флуда"""

RATE_LIMIT: str = "1/1second"
"Допустимая частота запросов к сервисам"
