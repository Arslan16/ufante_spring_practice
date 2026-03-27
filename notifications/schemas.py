from pydantic import BaseModel


class SubscriptionKeys(BaseModel):
    auth: str
    p256dh: str


class Subscription(BaseModel):
    endpoint: str
    keys: SubscriptionKeys


class Notification(BaseModel):
    recipients: list[int]
    title: str
    body: str
    url: str
