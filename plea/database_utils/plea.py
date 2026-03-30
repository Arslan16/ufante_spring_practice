from collections.abc import Sequence

from sqlalchemy import select, insert, update, RowMapping, func, desc
from sqlalchemy.sql import Select, Insert, Update
from sqlalchemy.ext.asyncio import AsyncSession

from models import (
    PleaTable,
    PleaTypeTable,
    PleaStatusesTable,
    DICT_TRANSLATIONS
)
from logger import logger


class PleaManager:
    DEFAULT_PLEA_STATUS: str = "Отправлено"

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(
        self,
        user_id: int | None = None
    ) -> Sequence[RowMapping]:
        """
        Получает весь список заявок по user id

        Args:
            user_id (int): Идентификатор пользователя

        Returns:
            Sequence[RowMapping] - список заявок
        """
        try:
            stmt: Select = select(
                PleaTable.id,
                PleaTable.user_id,
                PleaTypeTable.name.label("plea_type"),
                PleaStatusesTable.name.label("status"),
                PleaTable.adress,
                PleaTable.text,
                func.TO_CHAR(PleaTable.dateupd, 'DD.MM.YYYY HH24:MI:SS').label('dateupd')
            ).select_from(
                PleaTable
            ).join(
                PleaTypeTable, PleaTable.plea_type == PleaTypeTable.id
            ).join(
                PleaStatusesTable, PleaTable.status == PleaStatusesTable.id
            ).order_by(
                desc(PleaTable.id)
            )
            if isinstance(user_id, int):
                stmt = stmt.where(PleaTable.user_id == user_id)
            result = await self.session.execute(stmt)
            return result.mappings().all() or []
        except Exception as exc:
            logger.exception(exc, {"user_id": user_id})
            return []

    async def get_plea_type_id_by_name(
        self,
        plea_type: str
    ):
        """
        Извлекает идентификатор типа по его названию

        Args:
            plea_type (str): Текстовое обозначение типа заявки

        Returns:
            plea_id (int | None): Идентификатор типа, если он существует
        """
        try:
            stmt: Select = select(
                PleaTypeTable.id
            ).where(
                PleaTypeTable.name == plea_type
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc, {"plea_type": plea_type})

    async def create_plea(
        self,
        user_id: int,
        plea_type_id: int,
        plea_status_id: int,
        text: str,
        adress: str
    ) -> int | None:
        """
        Создает новую заявку

        Args:
            user_id (int): Идентификатор пользователя
            plea_type_id (int): Идентификатор типа заявки
            plea_status_id (int): Идентификатор статуса заявки
            text (str): Текст заявки

        Returns:
            plea_id (int | None): Идентификатор новой заявки, если создано успешно
        """
        try:
            stmt: Insert = insert(
                PleaTable
            ).values(
                user_id=user_id,
                plea_type=plea_type_id,
                status=plea_status_id,
                text=text,
                adress=adress
            ).returning(PleaTable.id)
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(
                exc,
                {
                    "user_id": user_id,
                    "plea_type_id": plea_type_id,
                    "plea_status_id": plea_status_id,
                    "text": text,
                    "adress": adress
                }
            )

    async def get_plea_types(self) -> list[str]:
        try:
            stmt: Select = select(
                PleaTypeTable.name
            )
            result = await self.session.scalars(stmt)
            return list(result.all())
        except Exception as exc:
            logger.exception(exc)
            return []

    def get_plea_type_fields(self) -> list[str]:
        """
        Извлекает необходимые поля для заполнения заявки

        Returns:
            result (list[str]): Список необходимых полей
        """
        try:
            return [
                DICT_TRANSLATIONS[PleaTable.adress.name],
                DICT_TRANSLATIONS[PleaTable.text.name]
            ]
        except Exception as exc:
            logger.exception(exc)
            return []

    async def get_status_id(self, status: str) -> int | None:
        """
        Извлекает ID статуса по его названию

        Args:
            status (str): статус заявки

        Returns:
            result (int | None): Идентификатор статуса или None
        """
        try:
            stmt: Select = select(
                PleaStatusesTable.id
            ).where(
                PleaStatusesTable.name == status
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc, {"plea_status_id": status})

    async def get_plea_by_id(
        self,
        plea_id: int
    ) -> RowMapping | None:
        """
        Извлекает данные заявки по ее ID.

        Args:
            plea_id (int): Идентификатор заявки

        Returns:
            result (RowMapping | None): словарь с данными заявки или None
        """
        try:
            stmt: Select = select(
                PleaTable.id,
                PleaTable.user_id,
                PleaTypeTable.name.label("plea_type"),
                PleaStatusesTable.name.label("status"),
                PleaTable.adress,
                PleaTable.text,
                func.TO_CHAR(PleaTable.dateupd, 'DD.MM.YYYY HH24:MI:SS').label('dateupd')
            ).select_from(
                PleaTable
            ).join(
                PleaTypeTable, PleaTable.plea_type == PleaTypeTable.id
            ).join(
                PleaStatusesTable, PleaTable.status == PleaStatusesTable.id
            ).where(
                PleaTable.id == plea_id
            )
            result = await self.session.execute(stmt)
            return result.mappings().first() or None
        except Exception as exc:
            logger.exception(exc, {"plea_id": plea_id})

    async def update_plea(
        self,
        plea_id: int,
        plea_type_id: int,
        plea_status_id: int,
        text: str,
        adress: str
    ):
        try:
            stmt: Update = update(
                PleaTable
            ).values(
                plea_type=plea_type_id,
                status=plea_status_id,
                text=text,
                adress=adress
            ).where(
                PleaTable.id == plea_id
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(
                exc,
                {
                    "plea_type_id": plea_type_id,
                    "plea_status_id": plea_status_id ,
                    "text": text,
                    "adress": adress
                }
            )
            return False

    async def get_avalaible_statuses(
        self
    ) -> list[str]:
        try:
            stmt: Select = select(
                PleaStatusesTable.name
            )
            result = await self.session.scalars(stmt)
            return list(result.all())
        except Exception as exc:
            logger.exception(exc)
            return []

    async def create_plea_status(
        self,
        name: str
    ) -> int | None:
        try:
            stmt: Insert = insert(
                PleaStatusesTable
            ).values(
                name=name
            ).returning(
                PleaStatusesTable.id
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc, {"plea_status_id": name})
