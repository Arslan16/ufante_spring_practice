import json
import os
from pathlib import Path

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    async_sessionmaker,
    create_async_engine
)


CURRENT_DIR: Path = Path(__file__).resolve().parent
"Абсолютный путь к текущей папке"

PROJECT_NAME: str = "notifications"
"Имя проекта для создания веб путей (root_path)"

ASYNC_ENGINE: AsyncEngine = create_async_engine(
    url=os.getenv("DATABASE_URL"),
    pool_pre_ping=True,
    json_serializer=lambda obj: json.dumps(obj, ensure_ascii=False)
)
"Асинхронный движок для соединения с базой данных"

HOST: str = os.getenv("HOST", "localhost")
"Хост на котором будет запускаться FastAPI, по умолчанию 'localhost'"

PORT: int = int(os.getenv("PORT", "8000"))
"Порт на котором будет запускаться FastAPI, по умолчанию 8000"

FASTAPI_ASYNC_SESSIONMAKER = async_sessionmaker(ASYNC_ENGINE, expire_on_commit=False)
"Специализированная для FastAPI асинхронная фабрика сессий БД. При вызове создает сессию"

PUBLIC_KEY_FILE = f"{CURRENT_DIR}/vapid_public.key"
"Путь к файлу, где записан публичный ключ приложения"

PRIVATE_KEY_FILE = f"{CURRENT_DIR}/vapid_private.key"
"Путь к файлу где записан приватный ключ приложения"

AUTHORIZE_SERVICE_URL: str = os.getenv("AUTHORIZE_SERVICE_URL")
"Адрес сервиса авторизации для провекри jwt"

SUCCESSFUL_CODE: int = 200
"Код успешного ответа по HTTP"

LOGSTASH_HOST: str = os.getenv("LOGSTASH_HOST")
"Хост (контейнер) в котором запущен logstash для отправки логов"

LOGSTASH_PORT: int = int(os.getenv("LOGSTASH_PORT", "5000"))
"Пор на котором котором запущен logstash для отправки логов"
