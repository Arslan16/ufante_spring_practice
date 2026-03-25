from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from .database_utils import SubscriptionManager
from .dependencies import get_notification_manager, get_subscription_manager
from .manager import NotificationManager


api_rt: APIRouter = APIRouter(prefix="/api")


@api_rt.post("/listen")
def send_push(
    request: Request,
    sub_manager: SubscriptionManager = Depends(get_subscription_manager),
    notification_manager: NotificationManager = Depends(get_notification_manager)
):
    ...


@api_rt.get("/vapid_key")
async def get_vapid_key(
    notification_manager: NotificationManager = Depends(get_notification_manager)
):
    return JSONResponse({"key": notification_manager.VAPID_PUBLIC_KEY})
