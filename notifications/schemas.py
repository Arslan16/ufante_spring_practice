from enum import Enum
from pydantic import BaseModel


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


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


class NotificationResult(BaseModel):
    success: bool
    status_code: int | None = None
