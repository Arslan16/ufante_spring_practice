import pytest
import httpx

from httpx import AsyncClient, ASGITransport
from main import app
from starlette import status


@pytest.fixture(scope="function")
async def ac():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_error_get(ac: AsyncClient):
    resp = await ac.get("/error")
    assert resp.status_code == status.HTTP_200_OK
    assert "Непредвиденная ошибка!" in resp.text


@pytest.mark.asyncio
async def test_get_handlers(ac: AsyncClient):
    resp = await ac.get("/login")
    assert resp.status_code == status.HTTP_200_OK
    assert "Логин" and "Пароль" in resp.text

    resp = await ac.get("/registration")
    assert resp.status_code == status.HTTP_200_OK
    assert "Логин" and "Пароль" in resp.text


@pytest.mark.asyncio
async def test_login_post_success(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    payload = {"login": "user", "password": "pass"}

    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK)

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/login", json=payload)
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_login_post_fail(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    payload = {"login": "user", "password": "wrong_pass"}
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(401)

    # Подменяем метод post у AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/login", json=payload)
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_login_post_service_unavailable(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    payload = {"login": "user", "password": "pass"}

    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            raise httpx.RequestError("Service down")

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)

    resp = await ac.post("/login", json=payload)
    assert resp.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert resp.json() == {"detail": "Authorization service unavailable"}


@pytest.mark.asyncio
async def test_registration_post_success(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    payload: dict = {"login": "XXXXXXXXXXX", "password": "1234566789"}
    # Создаем мок-ответ с нужным status_code
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK)

    # Подменяем метод post у AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/registration", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    assert "Текст" and "Новости" in resp.text


@pytest.mark.asyncio
async def test_registration_post_service_unavalaible(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    payload: dict = {"login": "XXXXXXXXXXX", "password": "1234566789"}
    # Создаем мок-ответ с нужным status_code
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            raise httpx.RequestError("")

    # Подменяем метод post у AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/registration", json=payload)
    assert resp.status_code == status.HTTP_503_SERVICE_UNAVAILABLE


@pytest.mark.asyncio
async def test_registration_post_service_return_error(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    payload: dict = {"login": "XXXXXXXXXXX", "password": "1234566789"}
    # Создаем мок-ответ с нужным status_code
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_409_CONFLICT)

    # Подменяем метод post у AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/registration", json=payload)
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp.json()["error"] == "Регистрация не удалась"
