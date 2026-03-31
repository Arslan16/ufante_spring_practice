from collections.abc import Sequence

from sqlalchemy import select, insert, update, delete, RowMapping, func, desc
from sqlalchemy.sql import Select, Insert, Update, Delete
from sqlalchemy.ext.asyncio import AsyncSession

from models import (
    NewsTable
)
from logger import logger


class NewsManager:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(
        self,
        user_id: int | None = None
    ) -> Sequence[RowMapping]:
        """
        Получает весь список новостей по user id

        Args:
            user_id (int): Идентификатор пользователя

        Returns:
            Sequence[RowMapping] - список заявок
        """
        try:
            stmt: Select = select(
                NewsTable.id,
                NewsTable.user_id,
                NewsTable.title,
                NewsTable.preview,
                func.TO_CHAR(NewsTable.dateupd, 'DD.MM.YYYY HH24:MI:SS').label('dateupd')
            ).order_by(
                desc(NewsTable.id)
            )
            if isinstance(user_id, int):
                stmt = stmt.where(NewsTable.user_id == user_id)
            result = await self.session.execute(stmt)
            return result.mappings().all() or []
        except Exception as exc:
            logger.exception(exc, {"user_id": user_id})
            return []

    async def create_news(
        self,
        user_id: int,
        title: str,
        preview: str,
        text: str
    ) -> int | None:
        """
        Создает новость с введенными данными

        Args:
            user_id (int): Идентификатор пользователя
            title (str): Заголовок новости
            preview (str): Спойлер новости
            text (str): Основной текст новости

        Returns:
            result (int | None): Идентификатор новости или None в случае ошибки
        """
        try:
            stmt: Insert = insert(
                NewsTable
            ).values(
                user_id=user_id,
                title=title,
                preview=preview,
                text=text
            ).returning(
                NewsTable.id
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(
                exc,
                {
                    "user_id": user_id,
                    "title": title,
                    "preview": preview,
                    "text": text
                }
            )

    async def get_news_by_id(
        self,
        news_id: int
    ) -> RowMapping | None:
        """
        Извлекает информацию о новости по её идентификатору

        Args:
            news_id (int): Идентификатор новости

        Returns:
            news (dict):
                ```
                {
                    "id": int,
                    "title": str,
                    "preview": str
                    "text": str
                }
                ```
        """
        try:
            stmt: Select = select(
                NewsTable.id,
                NewsTable.title,
                NewsTable.preview,
                NewsTable.text
            ).where(
                NewsTable.id == news_id
            )
            result = await self.session.execute(stmt)
            return result.mappings().first()
        except Exception as exc:
            logger.exception(exc)

    async def delete_news_by_id(
        self,
        news_id: int
    ) -> bool:
        try:
            stmt: Delete = delete(
                NewsTable
            ).where(
                NewsTable.id == news_id
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(exc, {"news_id": news_id})
            return False

    async def update_news_by_id(
        self,
        news_id: int,
        title: str,
        preview: str,
        text: str
    ) -> int | None:
        """
        обновляет новость по указанному ID

        Args:
            news_id (int): Идентификатор новости
            title (str): Заголовок новости
            preview (str): Спойлер новости
            text (str): Основной текст новости

        Returns:
            result (bool | None): Возникла ли ошибка в процессе обновления
        """
        try:
            stmt: Update = update(
                NewsTable
            ).values(
                title=title,
                preview=preview,
                text=text
            ).where(
                NewsTable.id == news_id
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(
                exc,
                {
                    "news_id": news_id,
                    "title": title,
                    "preview": preview,
                    "text": text
                }
            )
            return False
