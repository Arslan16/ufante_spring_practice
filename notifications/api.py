import asyncio

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from schemas import Subscription, Notification, UserContext, NotificationResult
from database_utils import SubscriptionManager
from dependencies import (
    authenticate_user,
    get_subscription_manager,
    get_notification_manager
)
from manager import NotificationManager
from models import UserSubscriptions
from logger import logger


api_rt: APIRouter = APIRouter(prefix="/api", dependencies=[Depends(authenticate_user)])
"Роутер отвечающий за прием запросов от других сервисов"


@api_rt.post("/subscribe")
async def subscribe_post_handler(
    request: Request,
    data: Subscription,
    user: UserContext = Depends(authenticate_user),
    manager: SubscriptionManager = Depends(get_subscription_manager)
):
    """
    Сохраняет информацию о подписке пользователя в базу данных

    Args:
        request (Request): Текущий HTTP запрос
        data (Subscription): pydantic модель с информацией о подписке
        user (UserContext): Информация о пользователе от сервиса авторизации
        manager (SubscriptionManager): Менеджер для управления подписками

    Returns:
        JSONResponse:
            - `{"ok": True}` - 200 в случае успеха
            - `{"ok": False, "error": str}` - 409 если подписка уже существует
    """
    if await manager.is_subscription_exists(data.endpoint):
        logger.error(
            "Попытка зарегестрировать уже существующую подписку!",
            {
                "request": logger.get_request_info(request),
                "user_id": user.id,
                "role": user.role
            }
        )
        # 409 Response Code - Conflict
        return JSONResponse({"ok": False, "error": "endpoint already exists!"}, status_code=409)

    await manager.create_subscription(
        user_id=user.id,
        endpoint=data.endpoint,
        auth=data.keys.auth,
        p256dh=data.keys.p256dh
    )
    logger.info(
        "Подписка создана!",
        {
            "request": logger.get_request_info(request),
            "user_id": user.id,
            "role": user.role
        }
    )
    return JSONResponse({"ok": True})


@api_rt.get("/vapid_key")
async def vapid_key_get_handler(
    manager: NotificationManager = Depends(get_notification_manager)
):
    """
    Возвращает публичный ключ для идентификации сервиса

    Args:
        manager (NotificationManager): менеджер для отправки уведомлений
    """
    return JSONResponse({"key": manager.VAPID_PUBLIC_KEY})


@api_rt.post("/notify")
async def notify_post_handler(
    request: Request,
    data: Notification,
    subscription_manager: SubscriptionManager = Depends(get_subscription_manager),
    notification_manager: NotificationManager = Depends(get_notification_manager)
):
    """
    Отправляет уведомления указанным пользователям.
    По списку user_id извлекает из базы необходимые для отправки endpoints.
    Уведомление отправляется с указанным в JSON title, body, url.

    Args:
        request (Request): Текущий HTTP запрос
        data (Notification): Pydantic модель с информацией о уведомлении
        subscription_manager (SubscriptionManager): Менеджер подписок
        notification_manager (NotificationManager): Менеджер уведомлений

    Returns:
        JSONResponse: {"ok": True}
    """
    request_info: dict = logger.get_request_info(request)
    notification_info: dict = {
        "title": data.title,
        "body": data.body,
        "url": data.url
    }
    logger.info(
        "Запрос на отправку уведомления принят!",
        {
            "request": request_info,
            "count": len(data.recipients),
            "title": data.title
        }
    )
    # Лимит одновременных уведомлений
    sem = asyncio.Semaphore(10)

    async def send_notification(subscription: UserSubscriptions):
        async with sem:
            try:
                subscription_data = notification_manager.gen_subscription_data(
                    endpoint=subscription.endpoint,
                    auth=subscription.auth,
                    p256dh=subscription.p256dh
                )
                result: NotificationResult = await notification_manager.notify(
                    subscription_data=subscription_data,
                    **notification_info
                )
                log_payload = {
                    "request": request_info,
                    "notification": notification_info,
                    "status_code": result.status_code,
                    "subscription_id": subscription.id,
                    "user_id": subscription.user_id
                }

                if result.success:
                    logger.info("Уведомление отправлено!", data=log_payload)
                else:
                    logger.error("Ошибка при отправке уведомления!", data=log_payload)
                    if result.status_code in (401, 404, 410):
                        await subscription_manager.delete_subscription(subscription.id)
                        logger.info(
                            "Подписка удалена из базы",
                            {
                                "request": request_info,
                                "status_code": result.status_code,
                                "subscription_id": subscription.id,
                                "user_id": subscription.user_id
                            }
                        )
            except Exception as exc:
                logger.error(
                    f"{type(exc)} Исключение при отправке уведомления",
                    {
                        "request": request_info,
                        "notification": notification_info,
                        "subscription_id": subscription.id,
                        "user_id": subscription.user_id
                    }
                )

    tasks = []
    for recipient_id in data.recipients:
        subscriptions = await subscription_manager.get_subscription_info_by_user_id(recipient_id)
        for subscription in subscriptions:
            tasks.append(send_notification(subscription))

    # Параллельно выполняем задачи
    await asyncio.gather(*tasks)
    return JSONResponse({"ok": True})
