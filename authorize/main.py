import uvicorn

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from slowapi import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded

from sqlalchemy.ext.asyncio import close_all_sessions

from api import api_rt
from config import (
    ASYNC_ENGINE,
    FASTAPI_ASYNC_SESSIONMAKER,
    HOST,
    PORT,
    PROJECT_NAME,
    limiter
)
from database_utils import UsersManager
from models import Table
from schemas import UserContext
from logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Запускается при старте FastAPI.
    Создает таблицы в бд и закрывает соединение с ней когда приложение завершает работу
    """
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.create_all)

    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        manager = UsersManager(session)
        if not await manager.is_user_exists("admin"):
            await manager.create_user("admin", "admin", UserContext.UserStatuses.admin.value)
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


@app.exception_handler(Exception)
async def exception_handler(request: Request, exc: Exception):
    logger.exception(exc, logger.get_request_info(request))
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )


app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(api_rt)


if __name__ == '__main__':
    uvicorn.run(app, host=HOST, port=int(PORT))
