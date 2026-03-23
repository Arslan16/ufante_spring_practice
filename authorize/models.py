from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase


class Table(DeclarativeBase):
    """Базовый класс для создания таблиц в бд через наследование"""
    ...


class UsersTable(Table):
    """Таблица хранящая пользователей"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, autoincrement=True, primary_key=True)
    login: Mapped[str] = mapped_column(String, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)
