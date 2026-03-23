import os
from pathlib import Path

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


CURRENT_DIR: Path = Path(__file__).resolve().parent
"Абсолютный путь к текущей папке"

PROJECT_NAME: str = "administrator"
"Имя проекта для создания веб путей (root_path)"

STATIC_FILES: StaticFiles  = StaticFiles(directory=CURRENT_DIR / "static")
"Путь к папке, в которой лежат статичные файлы(css/js)"

TEMPLATES: Jinja2Templates = Jinja2Templates(directory=CURRENT_DIR / "templates")
"Путь к папке, в которой лежат шаблоны страниц(html)"

HOST: str = os.getenv("HOST", "localhost")
"Хост на котором будет запускаться FastAPI, по умолчанию 'localhost'"

PORT: int = int(os.getenv("PORT", "8000"))
"Порт на котором будет запускаться FastAPI, по умолчанию 8000"
