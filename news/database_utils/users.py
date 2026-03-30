import hashlib

from sqlalchemy import insert, select, exists
from sqlalchemy.sql import Insert, Select
from sqlalchemy.ext.asyncio import AsyncSession

from schemas import UserContext
from models import UsersTable
from logger import logger


class UsersManager:
    def __init__(self, session: AsyncSession = None):
        self.session = session

    async def is_user_exists(
        self,
        user_id: int
    ):
        """
        Проверяет наличие пользователя по ID

        Args:
            user_id (int): Логин пользователя

        Returns:
            result (bool): Результат проверки. В случае ошибки выполнения возвращает `True` для предотвращения\n
            регистрации существующего пользователя
        """
        try:
            stmt: Select = select(
                exists(
                    UsersTable.id
                )
            ).where(
                UsersTable.id == user_id
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc, {"user_id": user_id})
            return True # Чтоб не было регистраций, пока есть ошибки

    async def create_user(
        self,
        login: str,
        password: str,
        role: str = UserContext.UserStatuses.client.value
    ) -> int | None:
        """
        Создает нового пользователя с введенными данными

        Args:
            login (str): Логин нового пользователя
            password (str): Исходный пароль пользователя (Хэшируется перед записью в бд)

        Returns:
            result (int): Идентификатор созданного пользователя или None в случае ошибки
        """
        try:
            stmt: Insert = insert(
                UsersTable
            ).values(
                login=login,
                password=hashlib.sha256(password.encode("utf8")).hexdigest(),
                role=role
            ).returning(
                UsersTable.id
            )
            user_id = await self.session.scalar(stmt)
            return user_id
        except Exception as exc:
            logger.exception(exc, {"login": login, "role": role})

    async def upsert_user(
        self,
        user_id: int,
        role: str
    ):
        """
        UPdate or inSERT пользователя (Создание или обновление существующего)

        Args:
            user_id (int): Идентификатор пользователя
            role (str): Роль пользователя
        """
        try:
            incoming_user: UsersTable = UsersTable(
                id=user_id,
                role=role
            )
            await self.session.merge(incoming_user)
        except Exception as exc:
            logger.exception(exc, {"user_id": user_id, "role": role})

    async def get_user_ids_by_status(
        self,
        role: UserContext.UserStatuses
    ) -> list[str]:
        try:
            stmt: Select = select(
                UsersTable.id
            ).where(
                UsersTable.role == role.value
            )
            result = await self.session.scalars(stmt)
            return list(result)
        except Exception as exc:
            logger.exception(exc, {"role": role})
            return []
