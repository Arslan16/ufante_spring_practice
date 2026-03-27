import asyncio
import httpx

from core.config import NOTIFICATION_SERVICE_URL


async def _send_notification(
    recipients: list[int],
    title: str,
    body: str,
    url: str,
    cookies: dict[str, str]
):
    async with httpx.AsyncClient() as client:
        await client.post(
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


async def send_notification(
    recipients: list[int],
    title: str,
    body: str,
    url: str,
    cookies: dict[str, str]
):
    try:
        asyncio.create_task(
            _send_notification(recipients, title, body, url, cookies)
        )
    except Exception as exc:
        print(exc)
