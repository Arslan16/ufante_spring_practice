from sqlalchemy import JSON, BigInteger
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Table(DeclarativeBase):
    """Базовый класс для создания таблиц в бд через наследование"""


class UserSubscription(Table):
    """Хранит ID пользователя и ключи для отправки уведомлений и типы уведомлений на которые подписан пользователь"""
    __tablename__: str = "user_subscriptions"

    id: Mapped[int] = mapped_column(BigInteger, autoincrement=True, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    subscription_info: Mapped[dict] = mapped_column(JSON, nullable=False)
    subscribed_events: Mapped[list[str]] = mapped_column(JSON, default=[])

