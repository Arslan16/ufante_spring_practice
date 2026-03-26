import asyncio
import httpx

from core.config import NOTIFICATION_SERVICE_URL


client = httpx.AsyncClient()


async def _send_notification(
    message: str,
    payload: dict
):
    async with client:
        await client.post(
            NOTIFICATION_SERVICE_URL,
            headers={
                "Content-Type": "application/json"
            },
            json={
                ""
                "message": message,
                "payload": payload
            }
        )


async def send_notification(
    recipients: list[int],
    message: str,
    payload: dict
):
    try:
        await asyncio.to_thread(_send_notification, recipients, message, payload)
    except Exception as exc:
        print(exc)
