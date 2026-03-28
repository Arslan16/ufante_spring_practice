FROM python:3.12-slim

RUN pip install uv

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen

COPY authorize/ ./authorize

CMD ["uv", "run", "python", "-m", "authorize.main"]
