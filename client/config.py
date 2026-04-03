import os
from pathlib import Path

from slowapi import Limiter
from slowapi.util import get_remote_address

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


CURRENT_DIR: Path = Path(__file__).resolve().parent
"Абсолютный путь к текущей папке"

PROJECT_NAME: str = "client"
"Имя проекта для создания веб путей (root_path)"

STATIC_FILES: StaticFiles  = StaticFiles(directory=CURRENT_DIR / "static")
"Путь к папке, в которой лежат статичные файлы(css/js)"

TEMPLATES: Jinja2Templates = Jinja2Templates(directory=CURRENT_DIR / "templates")
"Путь к папке, в которой лежат шаблоны страниц(html)"

HOST: str = os.getenv("HOST", "localhost")
"Хост на котором будет запускаться FastAPI, по умолчанию 'localhost'"

PORT: int = int(os.getenv("PORT", "8000"))
"Порт на котором будет запускаться FastAPI, по умолчанию 8000"

AUTHORIZE_SERVICE_URL: str = os.getenv("AUTHORIZE_SERVICE_URL")
"Адрес сервиса авторизации для провекри jwt"

PLEA_SERVICE_URL: str = os.getenv("PLEA_SERVICE_URL")
"Адрес сервиса заявок"

NOTIFICATION_SERVICE_URL: str = os.getenv("NOTIFICATION_SERVICE_URL")
"Адрес сервиса уведомлений"

SUCCESSFUL_CODE: int = 200
"Код успешного ответа по HTTP"

limiter: Limiter = Limiter(key_func=get_remote_address)
"""Ограничитель запросов для FastAPI для предотварщения спама и флуда"""

RATE_LIMIT: str = os.getenv("RATE_LIMIT", "1/1second")
"Допустимая частота запросов к сервисам"

LOGSTASH_HOST: str = os.getenv("LOGSTASH_HOST")
"Хост (контейнер) в котором запущен logstash для отправки логов"

LOGSTASH_PORT: int = int(os.getenv("LOGSTASH_PORT", "5000"))
"Пор на котором котором запущен logstash для отправки логов"

NEWS_SERVICE_URL: str = os.getenv("NEWS_SERVICE_URL")
"Адрес сервиса новостей"
