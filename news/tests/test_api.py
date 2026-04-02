import pytest
from httpx import AsyncClient, ASGITransport
from hypothesis import given, settings
from starlette import status
from sqlalchemy.ext.asyncio import AsyncSession

from main import app
from models import Table
from database_utils import NewsManager, UsersManager
from dependencies import async_session_generator, authenticate_user
from schemas import UserContext

from .factories import (
    engine,
    test_async_session_maker,
    my_hypothesis_settings,
    title_factory,
    preview_factory,
    text_factory
)


async def fake_auth_override():
    return UserContext(id=1, role=UserContext.UserStatuses.admin.value)


app.dependency_overrides[authenticate_user] = fake_auth_override

test_user_id: int = 999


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
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.pop(async_session_generator, None)


@given(
    title=title_factory,
    preview=preview_factory,
    text=text_factory
)
@settings(**my_hypothesis_settings)
@pytest.mark.asyncio
async def test_news_crud_hypothesis(ac, title, preview, text):
    # --- CREATE ---
    news_payload = {"title": title, "preview": preview, "text": text}
    resp_create = await ac.post("/api/create", json=news_payload)
    assert resp_create.status_code == status.HTTP_200_OK
    data_create = resp_create.json()
    assert data_create["ok"] is True
    news_id = data_create["id"]

    # --- READ ---
    resp_get = await ac.post("/api/get_news", json={"id": news_id})
    assert resp_get.status_code == status.HTTP_200_OK
    news = resp_get.json()["news"]
    assert news["title"] == title
    assert news["preview"] == preview
    assert news["text"] == text

    # --- UPDATE ---
    updated_payload = {"id": news_id, "title": f"{title}_upd", "preview": f"{preview}_upd", "text": f"{text}_upd"}
    resp_update = await ac.post("/api/update", json=updated_payload)
    assert resp_update.status_code == status.HTTP_200_OK
    assert resp_update.json()["ok"] is True

    # Проверяем обновление
    resp_get2 = await ac.post("/api/get_news", json={"id": news_id})
    updated_news = resp_get2.json()["news"]
    assert updated_news["title"] == f"{title}_upd"

    # --- DELETE ---
    resp_delete = await ac.post("/api/delete", json={"id": news_id})
    assert resp_delete.status_code == status.HTTP_200_OK
    assert resp_delete.json()["ok"] is True

    # Проверяем удаление
    resp_get3 = await ac.post("/api/get_news", json={"id": news_id})
    assert resp_get3.status_code == status.HTTP_404_NOT_FOUND
    assert resp_get3.json()["ok"] is False


@pytest.mark.asyncio
async def test_news_manager_exceptions(monkeypatch, session: AsyncSession):
    manager = NewsManager(session)

    async def raise_exception(*args, **kwargs):
        raise Exception("fail_create")

    monkeypatch.setattr(manager.session, "execute", raise_exception)
    monkeypatch.setattr(manager.session, "scalar", raise_exception)
    result = await manager.create_news(1, "a", "b", "c")
    assert result is None

    result2 = await manager.get_news_by_id(test_user_id)
    assert result2 is None

    result3 = await manager.delete_news_by_id(test_user_id)
    assert result3 is False

    result4 = await manager.update_news_by_id(test_user_id, "t", "p", "x")
    assert result4 is False


@pytest.mark.asyncio
async def test_users_manager_crud(session: AsyncSession):
    manager = UsersManager(session)

    await manager.upsert_user(user_id=test_user_id, role=UserContext.UserStatuses.admin.value)
    ids = await manager.get_user_ids_by_status(UserContext.UserStatuses.admin)
    assert test_user_id in ids

    ids_empty = await manager.get_user_ids_by_status(UserContext.UserStatuses.client)
    assert test_user_id not in ids_empty


@pytest.mark.asyncio
async def test_users_manager_exceptions(monkeypatch, session: AsyncSession):
    manager = UsersManager(session)
    async def raise_exception(*args, **kwargs):
        raise Exception("fail_create")

    monkeypatch.setattr(manager.session, "execute", raise_exception)
    monkeypatch.setattr(manager.session, "scalar", raise_exception)
    monkeypatch.setattr(manager.session, "merge", raise_exception)

    await manager.upsert_user(1, "role")  # просто проверяем, что не падает

    monkeypatch.setattr(manager.session, "scalars", raise_exception)
    ids = await manager.get_user_ids_by_status(UserContext.UserStatuses.client)
    assert ids == []
