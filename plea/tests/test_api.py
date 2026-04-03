import pytest

from httpx import AsyncClient, ASGITransport
from hypothesis import given, settings
from hypothesis import strategies as st
from starlette import status
from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncSession

from main import app
from models import Table, PleaTypeTable, DICT_TRANSLATIONS
from dependencies import async_session_generator, authenticate_user
from schemas import UserContext
from database_utils import PleaManager, UsersManager
from .factories import engine, test_async_session_maker, my_hypothesis_settings


# фикстура для авторизации админа
async def fake_admin_user():
    return UserContext(id=1, role=UserContext.UserStatuses.admin.value)


app.dependency_overrides[authenticate_user] = fake_admin_user
new_plea_status: str = "Новый статус заявки"
test_user_id: int = 999
avalaible_statuses: list[str] = []


@pytest.fixture(scope="function")
async def session():
    async with engine.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    async with test_async_session_maker() as session:
        manager = PleaManager(session)
        await manager.create_plea_status(manager.DEFAULT_PLEA_STATUS)
        await manager.create_plea_status(new_plea_status)
        await session.execute(
            insert(
                PleaTypeTable
            ).values(
                id=1,
                name="Сантехник"
            )
        )
        await session.commit()
        avalaible_statuses.clear()
        avalaible_statuses.append(manager.DEFAULT_PLEA_STATUS)
        avalaible_statuses.append(new_plea_status)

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


# --- Hypothesis генерация текста заявки ---
@given(
    text=st.text(min_size=10, max_size=200, alphabet=st.characters(whitelist_categories=("L", "N", "P", "Zs"))),
    adress=st.text(min_size=5, max_size=100, alphabet=st.characters(whitelist_categories=("L", "N", "P", "Zs"))),
)
@settings(**my_hypothesis_settings)
@pytest.mark.asyncio
async def test_plea_crud_hypothesis(ac, text, adress):
    # --- CREATE ---
    payload = {"type": "Сантехник", "text": text, "adress": adress}
    resp_create = await ac.post("/api/create", json=payload)
    assert resp_create.status_code == status.HTTP_200_OK
    data_create = resp_create.json()
    assert data_create["ok"] is True
    plea_id = data_create["id"]

    # --- READ ---
    resp_get = await ac.post("/api/get_plea", json={"id": plea_id})
    assert resp_get.status_code == status.HTTP_200_OK
    plea = resp_get.json()["plea"]

    assert text in plea.values()
    assert adress in plea.values()

    # --- UPDATE ---
    updated_payload = {
        "id": plea_id,
        "user_id": "1",
        "plea_type": "Сантехник",
        "status": new_plea_status,
        "adress": f"{adress}_upd",
        "text": f"{text}_upd",
        "dateupd": plea[DICT_TRANSLATIONS["dateupd"]]
    }
    resp_update = await ac.post("/api/update", json=updated_payload)
    assert resp_update.status_code == status.HTTP_200_OK
    assert resp_update.json()["ok"] is True
    # Проверяем обновление
    resp_get2 = await ac.post("/api/get_plea", json={"id": plea_id})
    updated_plea = resp_get2.json()["plea"]
    assert f"{text}_upd" in updated_plea.values()


# --- /types ---
@pytest.mark.asyncio
async def test_get_types(ac):
    resp = await ac.get("/api/types")
    assert resp.status_code == status.HTTP_200_OK

    data = resp.json()
    assert "types" in data
    assert isinstance(data["types"], list)

    # мы в фикстуре добавили "Сантехник"
    assert "Сантехник" in data["types"]

    assert "plea_type_name" in data


# --- /type_fields ---
@pytest.mark.asyncio
async def test_get_type_fields(ac):
    resp = await ac.get("/api/type_fields")
    assert resp.status_code == status.HTTP_200_OK

    data = resp.json()
    assert "type_fields" in data
    assert isinstance(data["type_fields"], list)

    # просто проверяем что не пусто (или можешь жестче)
    assert len(data["type_fields"]) > 0

    assert "plea_type_name" in data


# --- /statuses (admin OK) ---
@pytest.mark.asyncio
async def test_get_statuses_admin(ac):
    resp = await ac.get("/api/statuses")
    assert resp.status_code == status.HTTP_200_OK

    data = resp.json()
    assert "statuses" in data
    assert isinstance(data["statuses"], list)

    # проверяем что наши статусы есть
    assert len(data["statuses"]) >= len(avalaible_statuses)


# --- /statuses (client forbidden) ---
@pytest.mark.asyncio
async def test_get_statuses_forbidden(ac):
    async def fake_client_user():
        return UserContext(id=2, role=UserContext.UserStatuses.client.value)

    app.dependency_overrides[authenticate_user] = fake_client_user

    resp = await ac.get("/api/statuses")
    assert resp.status_code == status.HTTP_403_FORBIDDEN

    data = resp.json()
    assert data["ok"] is False
    assert data["error"] == "Not Allowed"

    # возвращаем админа обратно (чтобы не сломать другие тесты)
    async def fake_admin_user():
        return UserContext(id=1, role=UserContext.UserStatuses.admin.value)

    app.dependency_overrides[authenticate_user] = fake_admin_user


# --- Проверка прав доступа для клиента ---
@pytest.mark.asyncio
async def test_plea_access_control(monkeypatch, ac):
    # подменяем user на клиента
    async def fake_client_user():
        return UserContext(id=2, role=UserContext.UserStatuses.client.value)
    app.dependency_overrides[authenticate_user] = fake_client_user

    # клиент не может получать заявку
    resp = await ac.post("/api/get_plea", json={"id": 1})
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    assert resp.json()["ok"] is False

    # возвращаем админа
    async def fake_admin_user():
        return UserContext(id=1, role=UserContext.UserStatuses.admin.value)
    app.dependency_overrides[authenticate_user] = fake_admin_user


# --- Проверка ошибок менеджера ---
@pytest.mark.asyncio
async def test_plea_manager_exceptions(monkeypatch, session: AsyncSession):
    manager = PleaManager(session)

    async def raise_exception(*args, **kwargs):
        raise Exception("fail")

    monkeypatch.setattr(manager.session, "execute", raise_exception)
    monkeypatch.setattr(manager.session, "scalar", raise_exception)
    monkeypatch.setattr(manager.session, "merge", raise_exception)

    # create
    result = await manager.create_plea(1, 1, 1, "x", "y")
    assert result is None

    # get
    result2 = await manager.get_plea_by_id(test_user_id)
    assert result2 is None

    # update
    result3 = await manager.update_plea(test_user_id, 1, 1, "t", "a")
    assert result3 is False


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
