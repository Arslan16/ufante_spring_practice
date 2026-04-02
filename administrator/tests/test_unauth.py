import httpx
import pytest
from main import app
from starlette import status


@pytest.fixture(scope="function")
async def ac():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_login_post_success(ac, monkeypatch):
    payload = {"login": "user", "password": "pass"}

    # Создаем мок-ответ с нужным status_code
    class MockResponse:
        status_code = status.HTTP_200_OK
        cookies = {}

    async def mock_post(*args, **kwargs):
        return MockResponse()

    # Подменяем метод post у httpx.AsyncClient
    monkeypatch.setattr("httpx.AsyncClient.post", mock_post)

    resp = await ac.post("/login", json=payload)

    # Роут вернет TemplateResponse с кодом status.HTTP_200_OK
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_login_post_fail(ac):
    payload = {"login": "user", "password": "wrong_pass"}

    resp = await ac.post("/login", json=payload)
    assert resp.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_503_SERVICE_UNAVAILABLE)


@pytest.mark.asyncio
async def test_login_post_service_unavailable(ac, monkeypatch):
    payload = {"login": "user", "password": "pass"}

    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            raise httpx.RequestError("Service down")

    # Заменяем httpx.AsyncClient на наш мок-класс
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)

    resp = await ac.post("/login", json=payload)
    assert resp.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert resp.json() == {"detail": "Authorization service unavailable"}
