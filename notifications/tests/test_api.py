import pytest

from httpx import AsyncClient, ASGITransport
from pywebpush import WebPushException
from starlette import status
from sqlalchemy.ext.asyncio import AsyncSession

from main import app
from models import Table
from dependencies import async_session_generator, authenticate_user
from schemas import UserContext
from database_utils import SubscriptionManager
from .factories import engine, test_async_session_maker


# фикстура для авторизации админа
async def fake_admin_user():
    return UserContext(id=1, role=UserContext.UserStatuses.admin.value)


app.dependency_overrides[authenticate_user] = fake_admin_user
new_plea_status: str = "Новый статус заявки"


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


# --- NOTIFY SUCCESS (через manager) ---
@pytest.mark.asyncio
async def test_notify_success(ac, session, monkeypatch):
    manager = SubscriptionManager(session)

    await manager.create_subscription(
        user_id=1,
        endpoint="https://notify.endpoint/1",
        auth="auth",
        p256dh="p256dh"
    )

    class FakeResponse:
        status = 201

    async def fake_webpush_async(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr("manager.webpush_async", fake_webpush_async)

    payload = {
        "title": "test",
        "body": "test body",
        "url": "/",
        "recipients": [1]
    }

    resp = await ac.post("/api/notify", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["ok"] is True


@pytest.mark.asyncio
async def test_notify_delete_subscription_on_error(ac, session, monkeypatch):
    manager = SubscriptionManager(session)

    user_id = await manager.create_subscription(
        user_id=1,
        endpoint="https://notify.endpoint/error",
        auth="auth",
        p256dh="p256dh"
    )
    await session.commit()

    subs = await manager.get_subscription_info_by_user_id(user_id)
    assert len(subs) > 0
    async def fake_webpush_async(*args, **kwargs):
        raise WebPushException("fail", response=type("obj", (), {"status": 410}))

    monkeypatch.setattr("manager.webpush_async", fake_webpush_async)

    payload = {
        "title": "fail",
        "body": "fail",
        "url": "/",
        "recipients": [user_id]
    }

    resp = await ac.post("/api/notify", json=payload)
    assert resp.status_code == status.HTTP_200_OK

    # проверяем удаление через manager
    subs_after = await manager.get_subscription_info_by_user_id(user_id)

    assert len(subs_after) == 0


# --- NOTIFY MULTIPLE RECIPIENTS ---
@pytest.mark.asyncio
async def test_notify_multiple_recipients(ac, session, monkeypatch):
    manager = SubscriptionManager(session)
    recipients = [1, 2]
    await manager.create_subscription(
        user_id=recipients[0],
        endpoint="https://endpoint/1",
        auth="a",
        p256dh="b"
    )
    assert await manager.is_subscription_exists("https://endpoint/1") is True
    await manager.create_subscription(
        user_id=recipients[1],
        endpoint="https://endpoint/2",
        auth="a",
        p256dh="b"
    )
    assert await manager.is_subscription_exists("https://endpoint/2") is True
    calls = []

    class FakeResponse:
        status = 200

    async def fake_webpush_async(*args, **kwargs):
        calls.append(1)
        return FakeResponse()

    monkeypatch.setattr("manager.webpush_async", fake_webpush_async)

    payload = {
        "title": "multi",
        "body": "multi",
        "url": "/",
        "recipients": recipients
    }

    resp = await ac.post("/api/notify", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["ok"] is True

    assert len(calls) == len(recipients)
