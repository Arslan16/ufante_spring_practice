import json
import os

from pathlib import Path

from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine


CURRENT_DIR: Path = Path(__file__).resolve().parent
"Абсолютный путь к текущей папке"

PROJECT_NAME: str = "authorize"
"Имя проекта для создания веб путей (root_path)"

ASYNC_ENGINE: AsyncEngine = create_async_engine(
    url=os.getenv("DATABASE_URL"),
    pool_pre_ping=True,
    future=True,
    json_serializer=lambda obj: json.dumps(obj, ensure_ascii=False)
)
"Асинхронный движок для соединения с базой данных"

FASTAPI_ASYNC_SESSIONMAKER = async_sessionmaker(ASYNC_ENGINE, expire_on_commit=False)
"Специализированная для FastAPI асинхронная фабрика сессий БД. При вызове создает сессию"

JWT_SECRET = os.getenv("JWT_SECRET", "localhost")

HOST: str = os.getenv("HOST", "localhost")
"Хост на котором будет запускаться FastAPI, по умолчанию 'localhost'"

PORT: int = int(os.getenv("PORT", "8001"))
"Порт на котором будет запускаться FastAPI, по умолчанию 8001"

limiter: Limiter = Limiter(key_func=get_remote_address)
"""Ограничитель запросов для FastAPI для предотварщения спама и флуда"""

RATE_LIMIT: str = "1/1second"
"Допустимая частота запросов к сервисам"

LOGSTASH_HOST: str = os.getenv("LOGSTASH_HOST")
"Хост (контейнер) в котором запущен logstash для отправки логов"

LOGSTASH_PORT: int = int(os.getenv("LOGSTASH_PORT", "5000"))
"Пор на котором котором запущен logstash для отправки логов"
