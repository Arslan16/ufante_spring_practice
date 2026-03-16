import pytest
import asyncio

# from unittest.mock import AsyncMock, patch
# from hypothesis import given, settings
# from hypothesis import strategies as st
# from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Table
from .factories import engine, test_async_session_maker


@pytest.fixture(scope="function")
async def session():
    async with engine.begin() as conn:
        await conn.run_sync(Table().metadata.drop_all)
        await conn.run_sync(Table().metadata.create_all)

    async with test_async_session_maker() as session:
        yield session

    await engine.dispose()


@pytest.fixture(autouse=True)
async def clear_db(session):
    loop = asyncio.get_running_loop()
    for table in reversed(Table.metadata.sorted_tables):
        await loop.run_in_executor(None, session.execute, table.delete)
    await session.commit()


@pytest.fixture(autouse=True)
async def cleanup_session(session: AsyncSession):
    yield
    await session.rollback()
