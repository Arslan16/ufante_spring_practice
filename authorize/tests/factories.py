import os
import uuid

from hypothesis import HealthCheck
from hypothesis import strategies as st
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


login_factory=st.text(
    alphabet=st.characters(categories=("Ll", "Lu", "Nd")),
    min_size=6,
    max_size=20
)


@st.composite
def password_factory(draw) -> str:
    """Генератор паролей"""
    return str(uuid.uuid4())[:12]

# Возможные исключения для моков
insert_user_exceptions = [
    Exception("DB insert failed"),
    TypeError("Invalid type"),
]

select_user_exceptions = [
    Exception("DB select failed"),
    AttributeError("Missing attribute"),
]

password_check_exceptions = [
    Exception("Hashing failed"),
]
