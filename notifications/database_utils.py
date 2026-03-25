from sqlalchemy.ext.asyncio import AsyncSession


class SubscriptionManager:
    def __init__(self, session: AsyncSession):
        self.session = session

