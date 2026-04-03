import asyncio
import httpx

from config import NOTIFICATION_SERVICE_URL
from logger import logger


async def _send_notification(
    recipients: list[int],
    title: str,
    body: str,
    url: str,
    cookies: dict[str, str]
) -> httpx.Response:
    """
    Выполняет запрос на отправку уведомления к сервису уведомлений

    Args:
        recipients (list[int]): список идентификаторов пользователей, которым нужно отправить уведомление
        title (str): Заголовок уведомления
        body (str): Текст уведомления
        url (str): какая ссылка (Относительная или абсолютная) будет открыта по нажатию на уведомление
        cookies (dict[str, str]): Авторизационные cookie
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{NOTIFICATION_SERVICE_URL}/api/notify",
            headers={
                "Content-Type": "application/json"
            },
            json={
                "recipients": recipients,
                "title": title,
                "body": body,
                "url": url
            },
            cookies=cookies
        )
        logger.info(
            "Запрос на отправку уведомления отправлен!",
            {
                "status_code": response.status_code,
                "title": title,
                "count": len(recipients),
                "full_url": f"{NOTIFICATION_SERVICE_URL}/api/notify"
            }
        )
        return response


async def send_notification(
    recipients: list[int],
    title: str,
    body: str,
    url: str,
    cookies: dict[str, str]
) -> None:
    """
    Оборачивает отправку уведомления(_send_notification) в асинхронную задачу, которая не требует ожидания выполнения

    Args:
        recipients (list[int]): список идентификаторов пользователей, которым нужно отправить уведомление
        title (str): Заголовок уведомления
        body (str): Текст уведомления
        url (str): какая ссылка (Относительная или абсолютная) будет открыта по нажатию на уведомление
        cookies (dict[str, str]): Авторизационные cookie
    """
    try:
        asyncio.create_task(
            _send_notification(recipients, title, body, url, cookies)
        )
    except Exception as exc:
        logger.exception(exc)
