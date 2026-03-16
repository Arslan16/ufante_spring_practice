import uuid

from hypothesis import HealthCheck
from hypothesis import strategies as st

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine


engine: AsyncEngine = create_async_engine(
    "postgresql+asyncpg://postgres:postgres@localhost/ufanet_test_db",
    echo=False,
)

test_async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

my_hypothesis_settings = {
    "max_examples": 3,
    "derandomize": False,
    "deadline": None,
    "suppress_health_check": [HealthCheck.function_scoped_fixture, HealthCheck.too_slow]
}


@st.composite
def plea_factory(draw):
    return {
        "text": str(uuid.uuid4())[:10],
        "type": str(uuid.uuid4())[:10]
    }

