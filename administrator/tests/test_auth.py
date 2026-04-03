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
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"ok": True})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.get("/plea")

    assert resp.status_code == status.HTTP_200_OK
    # Тут можно проверить, что html содержит ожидаемый контент


@pytest.mark.asyncio
async def test_plea_post_handler_success(ac, monkeypatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"statuses": ["new", "in_progress"]})
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"ok": True, "plea": {"id": 1, "title": "Test Plea"}})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/plea", json={"id": 1})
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


@pytest.mark.asyncio
async def test_vapid_key_get_handler(ac, monkeypatch: pytest.MonkeyPatch):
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
async def test_subscribe_post_handler(ac, monkeypatch: pytest.MonkeyPatch):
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


@pytest.mark.asyncio
async def test_news_get_handler(ac, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def get(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json=[{"title": "ТИТУЛКА", "preview": "ПРЕВЬЮ"}])
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.get("/news")
    assert resp.status_code == status.HTTP_200_OK
    assert "ТИТУЛКА" in resp.text
    assert "ПРЕВЬЮ" in resp.text


@pytest.mark.asyncio
async def test_news_editor_post_handler(ac, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"news": {"title": "ТИТУЛКА", "preview": "ПРЕВЬЮ", "text": "ТЕКСТ"}})

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/news_editor", json={"id": 1})
    assert resp.status_code == status.HTTP_200_OK
    assert "Редактировать новость" in resp.text
    assert "single-news-editor" in resp.text

    resp = await ac.post("/news_editor", json={})
    assert resp.status_code == status.HTTP_200_OK
    assert "Создать новость" in resp.text
    assert "single-news-editor" in resp.text


@pytest.mark.asyncio
async def test_exception_news_editor_post_handler(ac, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            raise Exception()

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/news_editor", json={"id": 1})
    assert resp.status_code == status.HTTP_200_OK
    assert "single-news-editor" in resp.text


@pytest.mark.asyncio
async def test_read_news_post_handler(ac, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"news": {"title": "ТИТУЛКА", "text": "ТЕКСТ"}})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/read_news", json={"id": 1})
    assert resp.status_code == status.HTTP_200_OK
    assert "news_manage_div" in resp.text
    assert "news_content" in resp.text
    assert "ТЕКСТ" in resp.text


@pytest.mark.asyncio
async def test_create_news_post_handler(ac, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"ok": True})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/create_news", json={"id": 1})
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["ok"] is True


@pytest.mark.asyncio
async def test_delete_news_post_handler(ac, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"ok": True})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/delete_news", json={"id": 1})
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["ok"] is True


@pytest.mark.asyncio
async def test_update_news_post_handler(ac, monkeypatch: pytest.MonkeyPatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"ok": True})
    
    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    resp = await ac.post("/update_news", json={"id": 1})
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["ok"] is True
