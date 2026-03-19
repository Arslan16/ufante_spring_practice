from collections.abc import Sequence

from sqlalchemy import select, insert, RowMapping
from sqlalchemy.sql import Select, Insert
from sqlalchemy.ext.asyncio import AsyncSession

from .models import PleaTable, PleaTypeTable, DICT_TRANSLATIONS


class PleaManager:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(
        self,
        user_id: int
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
                PleaTable
            ).where(
                PleaTable.user_id == user_id
            )
            result = await self.session.execute(stmt)
            return result.mappings().all()
        except Exception as exc:
            print(exc)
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
            print(exc)

    async def create_plea(
        self,
        user_id: int,
        plea_type_id: int,
        plea_status_id: int,
        text: str,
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
                text=text
            ).returning(PleaTable.id)
            return await self.session.scalar(stmt)
        except Exception as exc:
            print(exc)

    async def get_plea_types(self) -> list[str]:
        try:
            stmt: Select = select(
                PleaTypeTable.name
            )
            return await self.session.scalars(stmt)
        except Exception as exc:
            print(exc)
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
            print(exc)
            return []
