from aiohttp import ClientResponse
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from core.dependencies import authenticate_user
from core.schemas import UserContext

from .schemas import Subscription, Notification
from .database_utils import SubscriptionManager
from .dependencies import get_subscription_manager, get_notification_manager
from .manager import NotificationManager


api_rt: APIRouter = APIRouter(prefix="/api", dependencies=[Depends(authenticate_user)])


@api_rt.post("/subscribe")
async def subscribe_post_handler(
    data: Subscription,
    user: UserContext = Depends(authenticate_user),
    manager: SubscriptionManager = Depends(get_subscription_manager)
):
    if await manager.is_subscription_exists(data.endpoint):
        return JSONResponse({"ok": False, "error": "endpoint already exists!"})

    await manager.create_subscription(
        user_id=user.id,
        endpoint=data.endpoint,
        auth=data.keys.auth,
        p256dh=data.keys.p256dh
    )
    return JSONResponse({"ok": True})


@api_rt.get("/vapid_key")
async def vapid_key_get_handler(
    manager: NotificationManager = Depends(get_notification_manager)
):
    return JSONResponse({"key": manager.VAPID_PUBLIC_KEY})


@api_rt.post("/notify")
async def notify_post_handler(
    data: Notification,
    subscription_manager: SubscriptionManager = Depends(get_subscription_manager),
    notification_manager: NotificationManager = Depends(get_notification_manager)
):
    # Технически легче использовать SQL конструкцию IN, но IN не так надежен
    # Поэтому итеративная отправка и извлечение endpoints
    for recipient_id in data.recipients:
        subscriptions = await subscription_manager.get_subscription_info_by_user_id(recipient_id)
        for subscription in subscriptions:
            # Try на единичную отправку, чтобы в случае ошибки с одним пользователем,
            # другим всё равно оставалась попытка отправить
            try:
                subscription_data = notification_manager.gen_subscription_data(
                    endpoint=subscription.endpoint,
                    auth=subscription.auth,
                    p256dh=subscription.p256dh
                )
                response = await notification_manager.notify(
                    subscription_data=subscription_data,
                    title=data.title,
                    body=data.body,
                    url=data.url
                )
                if isinstance(response, ClientResponse):
                    if response.status in (404, 410):
                        await subscription_manager.delete_subscription(subscription.id)
            except Exception as exc:
                print(exc)
