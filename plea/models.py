from datetime import datetime
from sqlalchemy import (
    BigInteger,
    String,
    DateTime
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column
)


class Table(DeclarativeBase):
    """Базовый класс для создания таблиц в бд через наследование"""
    ...


class PleaTypeTable(Table):
    """Хранит типы заявок: сантехник, электрик и тд"""
    __tablename__ = "plea_types"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, unique=True)


class PleaStatusesTable(Table):
    """Хранит возможные состояния заявок"""
    __tablename__ = "plea_statuses"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, unique=True)


class PleaTable(Table):
    """Хранит непосредственно сами заявки"""
    __tablename__ = "plea"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger)
    plea_type: Mapped[int] = mapped_column(BigInteger)
    adress: Mapped[str] = mapped_column(String)
    text: Mapped[str] = mapped_column(String)
    status: Mapped[int] = mapped_column(BigInteger)
    dateupd: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class UsersTable(Table):
    __tablename__: list[str] = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role: Mapped[str] = mapped_column(String, nullable=False)


DICT_TRANSLATIONS: dict[str: str] = {
    'id': 'Идентификатор',
    'user_id': 'Идентификатор пользователя',
    'plea_type': 'Тип заявки',
    'adress': 'Адрес',
    'text': 'Текст заявки',
    'status': 'Статус заявки',
    'dateupd': 'Дата создания'
}
"""Словарь переводов для UI чтобы не выводить названия полей базы данных"""
