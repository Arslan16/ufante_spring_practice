from sqlalchemy import select, exists, insert, delete
from sqlalchemy.sql import Select, Insert, Delete
from sqlalchemy.ext.asyncio import AsyncSession

from models import UserSubscriptions
from logger import logger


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
            logger.exception(exc)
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
            result = await self.session.scalar(stmt)
            return result
        except Exception as exc:
            logger.exception(exc, {"user_id": user_id})

    async def get_subscription_info_by_user_id(
        self,
        user_id: int
    ) -> list[UserSubscriptions]:
        try:
            stmt: Select = select(
                UserSubscriptions
            ).where(
                UserSubscriptions.user_id == user_id
            )
            result = await self.session.scalars(stmt)
            return list(result.all())
        except Exception as exc:
            logger.exception(exc, {"user_id": user_id})
            return []

    async def delete_subscription(
        self,
        subscription_id: int
    ):
        try:
            stmt: Delete = delete(
                UserSubscriptions
            ).where(
                UserSubscriptions.id == subscription_id
            )
            await self.session.execute(stmt)
        except Exception as exc:
            logger.exception(exc, {"subscription_id": subscription_id})
