from sqlalchemy import select, exists, insert
from sqlalchemy.sql import Select, Insert
from sqlalchemy.ext.asyncio import AsyncSession

from .models import UserSubscriptions


class SubscriptionManager:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def is_subscription_exists(
        self,
        endpoint: str
    ) -> bool:
        try:
            stmt: Select = select(
                exists(
                    UserSubscriptions.endpoint
                )
            ).where(
                UserSubscriptions.endpoint == endpoint
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            print(exc)
            return True

    async def create_subscription(
        self,
        user_id: int,
        endpoint: str,
        auth: str,
        p256dh: str
    ) -> int | None:
        try:
            stmt: Insert = insert(
                UserSubscriptions
            ).values(
                user_id=user_id,
                endpoint=endpoint,
                auth=auth,
                p256dh=p256dh
            ).returning(
                UserSubscriptions.id
            )
            await self.session.scalar(stmt)
        except Exception as exc:
            print(exc)

