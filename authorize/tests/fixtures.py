import pytest
import asyncio
from sqlalchemy.exc import OperationalError

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from main import app
from models import Table


@pytest.fixture(scope="session", autouse=True)
async def clear_db():
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)


@pytest.fixture(scope="function")
async def session():
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session
    await ASYNC_ENGINE.dispose()
