import os
import string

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

valid_chars = string.ascii_letters + string.digits + string.punctuation + " \n\t"

title_factory = st.text(min_size=5, max_size=50, alphabet=valid_chars)
preview_factory = st.text(min_size=5, max_size=100, alphabet=valid_chars)
text_factory = st.text(min_size=5, max_size=500, alphabet=valid_chars)

