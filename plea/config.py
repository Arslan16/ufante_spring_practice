import json
import os
from pathlib import Path

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine


CURRENT_DIR: Path = Path(__file__).resolve().parent
"Абсолютный путь к текущей папке"

PROJECT_NAME: str = "plea"
"Имя проекта для создания веб путей (root_path)"

ASYNC_ENGINE: AsyncEngine = create_async_engine(
    url=os.getenv("DATABASE_URL"),
    pool_pre_ping=True,
    json_serializer=lambda obj: json.dumps(obj, ensure_ascii=False)
)
"Асинхронный движок для соединения с базой данных"

STATIC_FILES: StaticFiles  = StaticFiles(directory=CURRENT_DIR / "static")
"Путь к папке, в которой лежат статичные файлы(css/js)"

TEMPLATES: Jinja2Templates = Jinja2Templates(directory=CURRENT_DIR / "templates")
"Путь к папке, в которой лежат шаблоны страниц(html)"

HOST: str = os.getenv("HOST", "localhost")
"Хост на котором будет запускаться FastAPI, по умолчанию 'localhost'"

PORT: int = int(os.getenv("PORT", "8000"))
"Порт на котором будет запускаться FastAPI, по умолчанию 8000"

FASTAPI_ASYNC_SESSIONMAKER = async_sessionmaker(ASYNC_ENGINE, expire_on_commit=False)
"Специализированная для FastAPI асинхронная фабрика сессий БД. При вызове создает сессию"

AUTHORIZE_SERVICE_URL: str = os.getenv("AUTHORIZE_SERVICE_URL", "http://authorize_app:8100")


