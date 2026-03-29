import logging
import sys
import uvicorn

from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import close_all_sessions
from slowapi import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded

from api import api_rt
from models import Table
from config import (
    ASYNC_ENGINE,
    HOST,
    PORT,
    PROJECT_NAME,
    FASTAPI_ASYNC_SESSIONMAKER,
    limiter
)
from database_utils import PleaManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Запускается при старте FastAPI.
    Создает таблицы в бд и закрывает соединение с ней когда приложение завершает работу
    """
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.create_all)

    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        manager = PleaManager(session)
        if await manager.get_status_id(manager.DEFAULT_PLEA_STATUS) is None:
            await manager.create_plea_status(manager.DEFAULT_PLEA_STATUS)
            await session.commit()
    yield

    await close_all_sessions()
    await ASYNC_ENGINE.dispose()


app: FastAPI = FastAPI(
    root_path=f"/{PROJECT_NAME}",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)
"Главное приложений FastAPI"

app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(api_rt)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    uvicorn.run(app, host=HOST, port=int(PORT))
