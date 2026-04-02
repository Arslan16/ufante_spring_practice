import httpx
import pytest
from dependencies import authenticate_user
from main import PROJECT_NAME, app
from schemas import UserContext
from starlette import status


async def fake_auth_override():
    return UserContext(id=1, role=UserContext.UserStatuses.admin.value)


app.dependency_overrides[authenticate_user] = fake_auth_override


@pytest.fixture(scope="function")
async def ac():
    transport = httpx.ASGITransport(app=app, root_path=f"/{PROJECT_NAME}")
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_plea_get_handler_success(ac, monkeypatch):
    # Мокаем клиент для возврата списка заявок
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return [{"id": 1, "plea": "Test Plea"}]

    async def mock_get(*args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    resp = await ac.get("/plea")
    print(f"test_plea_get_handler_success {resp.status_code=} {resp.json()=}")
    assert resp.status_code == status.HTTP_200_OK
    # Тут можно проверить, что html содержит ожидаемый контент


@pytest.mark.asyncio
async def test_plea_post_handler_success(ac, monkeypatch):
    # Мокаем POST и GET внутри plea_post_handler
    class MockPostResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"ok": True, "plea": {"id": 1, "title": "Test Plea"}}

    class MockGetResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"statuses": ["new", "in_progress"]}

    async def mock_post(self, *args, **kwargs):
        return MockPostResp()

    async def mock_get(self, *args, **kwargs):
        return MockGetResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)
    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    resp = await ac.post("/plea", json={"id": 1})
    print(f"test_plea_get_handler_success {resp.status_code=} {resp.json()=}")
    assert resp.status_code == status.HTTP_200_OK
    # Можно проверить, что TemplateResponse содержит данные о plea и statuses


@pytest.mark.asyncio
async def test_save_plea_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"ok": True}

    async def mock_post(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    data = {"id": 1, "title": "Test"}
    resp = await ac.post("/save_plea", json=data)
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_vapid_key_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"ok": True, "key": "vapid_test_key"}

    async def mock_get(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    resp = await ac.get("/vapid_key")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == {"ok": True, "key": "vapid_test_key"}


@pytest.mark.asyncio
async def test_subscribe_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"ok": True}

    async def mock_post(*args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    data = {"topic": "test_topic"}
    resp = await ac.post("/subscribe", json=data)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == {"ok": True}


@pytest.mark.asyncio
async def test_news_get_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return [{"id": 1, "title": "News 1"}]

    async def mock_get(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    resp = await ac.get("/news")
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_news_editor_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"news": {"id": 1, "title": "Edited News"}}  # фрагмент news

    async def mock_post(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    data = {"id": 1}
    resp = await ac.post("/news_editor", json=data)
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_create_news_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"ok": True, "news": {"id": 1}}

    async def mock_post(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    data = {"title": "New News", "content": "Test"}
    resp = await ac.post("/create_news", json=data)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == {"ok": True, "news": {"id": 1}}


@pytest.mark.asyncio
async def test_read_news_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"news": {"id": 1, "title": "Read News"}}  # фрагмент для modal

    async def mock_post(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    data = {"id": 1}
    resp = await ac.post("/read_news", json=data)
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_delete_news_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"ok": True}

    async def mock_post(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    data = {"id": 1}
    resp = await ac.post("/delete_news", json=data)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == {"ok": True}


@pytest.mark.asyncio
async def test_update_news_post_handler_success(ac, monkeypatch):
    class MockResp:
        status_code = status.HTTP_200_OK
        def json(self):
            return {"ok": True, "news": {"id": 1, "title": "Updated News"}}

    async def mock_post(self, *args, **kwargs):
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    data = {"id": 1, "title": "Updated News"}
    resp = await ac.post("/update_news", json=data)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == {"ok": True, "news": {"id": 1, "title": "Updated News"}}
