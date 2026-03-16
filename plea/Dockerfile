FROM python:3.12-slim

# установка uv
RUN pip install uv

# рабочая директория
WORKDIR /app

# сначала копируем только зависимости (для кеша docker)
COPY pyproject.toml uv.lock ./

# создаем venv и устанавливаем зависимости
RUN uv sync --frozen

# теперь копируем весь проект
COPY . .

# запуск приложения
CMD ["uv", "run", "python", "-m", "plea.main"]
