import pytest
import httpx
from hypothesis import given, settings

from main import app
from .factories import login_factory, password_factory, my_hypothesis_settings
from .fixtures import session, clear_db


@pytest.mark.asyncio    
@given(login=login_factory, password=password_factory())
@settings(**my_hypothesis_settings)
async def test_auth_failed(login, password):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        payload = {"login": login, "password": password}
        login_response = await ac.post("/api/login", json=payload, cookies=None)
        assert login_response.status_code == 401
        check_response = await ac.post("/api/check", json=payload, cookies=None)
        assert check_response.status_code == 400


@pytest.mark.asyncio    
@given(login=login_factory, password=password_factory())
@settings(**my_hypothesis_settings)
async def test_register_random(login, password):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        payload = {"login": login, "password": password}
        check_response = await ac.post("/api/check", json=payload, cookies=httpx.Cookies({"access_token": "pass"}))
        assert check_response.status_code == 401
        register_response = await ac.post("/api/register", json=payload)
        assert register_response.status_code in (200, 400)


@pytest.mark.asyncio
async def test_register_duplicate():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        login = "fixed_user"
        password = "12345678"
        resp = await ac.post("/api/register", json={"login": login, "password": password})
        assert resp.status_code == 200
        resp2 = await ac.post("/api/register", json={"login": login, "password": password})
        assert resp2.status_code == 400
        resp3 = await ac.post("/api/login", json={"login": login, "password": password})
        assert resp3.status_code == 200
