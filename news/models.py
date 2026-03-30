from datetime import datetime

from sqlalchemy import String, BigInteger, DateTime
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase


class Table(DeclarativeBase):
    """Базовый класс для создания таблиц в бд через наследование"""
    ...


class UsersTable(Table):
    __tablename__: list[str] = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role: Mapped[str] = mapped_column(String, nullable=False)


class NewsTable(Table):
    __tablename__: list[str] = "news"

    id: Mapped[int] = mapped_column(BigInteger, autoincrement=True, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    preview: Mapped[str] = mapped_column(String, nullable=False)
    text: Mapped[str] = mapped_column(String, nullable=False)
    dateupd: Mapped[DateTime] = mapped_column(DateTime, default=datetime.now)


DICT_TRANSLATIONS: dict[str: str] = {
    'id': 'Идентификатор',
    'user_id': 'Идентификатор пользователя',
    'dateupd': 'Дата создания',
    'title': 'Заголовок',
    'text': 'Текст',
    'preview': 'Абзац предпросмотра'
}
"""Словарь переводов для UI чтобы не выводить названия полей базы данных"""
