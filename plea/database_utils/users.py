from sqlalchemy import select
from sqlalchemy.sql import Select
from sqlalchemy.ext.asyncio import AsyncSession

from schemas import UserContext
from models import UsersTable
from logger import logger


class UsersManager:
    def __init__(self, session: AsyncSession = None):
        self.session = session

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
            logger.exception(exc, {"role": role.value})
            return []
