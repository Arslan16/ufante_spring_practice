import os

from hypothesis import HealthCheck
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

my_hypothesis_settings = {
    "max_examples": 3,
    "derandomize": False,
    "deadline": None,
    "suppress_health_check": [HealthCheck.function_scoped_fixture, HealthCheck.too_slow]
}


engine: AsyncEngine = create_async_engine(
    os.getenv("DATABASE_URL"),
    echo=False,
)

test_async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
