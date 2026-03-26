from pydantic import BaseModel


class SubscriptionKeys(BaseModel):
    auth: str
    p256dh: str


class Subscription(BaseModel):
    endpoint: str
    keys: SubscriptionKeys

