from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from core.dependencies import authenticate_user
from core.schemas import UserContext

from .schemas import Subscription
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

