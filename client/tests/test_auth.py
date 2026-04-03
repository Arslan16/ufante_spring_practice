import pytest
import httpx

from httpx import AsyncClient, ASGITransport
from starlette import status
from dependencies import authenticate_user
from main import app
from schemas import UserContext


async def fake_auth_override():
    return UserContext(id=1, role=UserContext.UserStatuses.admin.value)


app.dependency_overrides[authenticate_user] = fake_auth_override
app.user_middleware.clear()


@pytest.fixture(scope="function")
async def ac():

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_index_get(ac: AsyncClient):
    resp = await ac.get("/")
    assert resp.status_code == status.HTTP_200_OK
    assert "Новости" and "Заявки" in resp.text


@pytest.mark.asyncio
async def test_plea_get(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json=["1", "2", "3"])

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)

    resp = await ac.get("/plea")
    assert resp.status_code == status.HTTP_200_OK
    assert "newplea_btn" in resp.text


@pytest.mark.asyncio
async def test_plea_get_service_fail(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            raise httpx.RequestError("")

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)

    resp = await ac.get("/plea")
    assert resp.status_code == status.HTTP_200_OK
    assert "newplea_btn" in resp.text


@pytest.mark.asyncio
async def test_types_get_handler(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"types": ["FIRST_TYPE"], "plea_type_name": "ТИП"})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.get("/types")
    assert resp.status_code == status.HTTP_200_OK
    assert "newplea-workzone" in resp.text
    assert "FIRST_TYPE"  in resp.text


@pytest.mark.asyncio
async def test_plea_fields_post_handler(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"type_fields": ["FIRST_FIELD"], "plea_type_name": "ТИП"})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/plea_fields", json={"plea_type_value": "Сантехник"})
    assert resp.status_code == status.HTTP_200_OK
    assert "send_plea_btn" in resp.text
    assert "Сантехник"  in resp.text


@pytest.mark.asyncio
async def test_create_plea_post_handler(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"id": 1})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/create_plea", json={})
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["ok"] is True


@pytest.mark.asyncio
async def test_vapid_key_get_handler(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    vapid: str = "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"vapid_key": vapid})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.get("/vapid_key")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["vapid_key"] == vapid



@pytest.mark.asyncio
async def test_subscribe_post_handler(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"ok": True})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/subscribe", json={})
    assert resp.status_code == status.HTTP_200_OK
