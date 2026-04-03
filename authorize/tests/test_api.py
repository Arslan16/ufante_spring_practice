import httpx
import pytest
from hypothesis import given, settings
from httpx import ASGITransport, AsyncClient

from main import app
from database_utils import UsersManager
from dependencies import async_session_generator
from models import Table
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from .factories import login_factory, my_hypothesis_settings, password_factory, engine, test_async_session_maker


@pytest.fixture(scope="function")
async def session():
    async with engine.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    async with test_async_session_maker() as session:
        yield session
        await session.commit()

    await engine.dispose()


@pytest.fixture(scope="function")
async def ac(session: AsyncSession):
    app.dependency_overrides[async_session_generator] = lambda: session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test/api") as ac:
        yield ac

    app.dependency_overrides.pop(async_session_generator, None)


@pytest.mark.asyncio
@given(login=login_factory, password=password_factory())
@settings(**my_hypothesis_settings)
async def test_auth_failed(ac, login, password):
    payload = {"login": login, "password": password}
    login_response = await ac.post("/login", json=payload, cookies=None)
    assert login_response.status_code == status.HTTP_401_UNAUTHORIZED
    check_response = await ac.post("/check", json=payload, cookies=None)
    assert check_response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
@given(login=login_factory, password=password_factory())
@settings(**my_hypothesis_settings)
async def test_auth_success(ac, session, login, password):
    payload = {"login": login, "password": password}
    manager = UsersManager(session)
    await manager.create_user(login, password)
    await session.commit()
    login_response = await ac.post("/login", json=payload, cookies=None)
    assert login_response.status_code == status.HTTP_200_OK
    assert login_response.cookies["access_token"] is not None


@pytest.mark.asyncio
@given(login=login_factory, password=password_factory())
@settings(**my_hypothesis_settings)
async def test_register_random(ac, login, password):
    payload = {"login": login, "password": password}
    check_response = await ac.post("/check", json=payload, cookies=httpx.Cookies({"access_token": "pass"}))
    assert check_response.status_code == status.HTTP_401_UNAUTHORIZED
    register_response = await ac.post("/register", json=payload)
    assert register_response.status_code in (status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST)


@pytest.mark.asyncio
async def test_register_duplicate(ac):
    payload = {"login": "fixed_user", "password": "12345678"}
    resp = await ac.post("/register", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    resp2 = await ac.post("/register", json=payload)
    assert resp2.status_code == status.HTTP_400_BAD_REQUEST
    resp3 = await ac.post("/login", json=payload)
    assert resp3.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_register_fail(monkeypatch, ac):
    async def fake_exists(*args, **kwargs):
        return False

    async def fake_create(*args, **kwargs):
        return None

    monkeypatch.setattr("database_utils.UsersManager.is_user_exists", fake_exists)
    monkeypatch.setattr("database_utils.UsersManager.create_user", fake_create)

    resp = await ac.post("/register", json={"login": "xxxxxxxxxxxxxx", "password": "12345678"})
    assert resp.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
