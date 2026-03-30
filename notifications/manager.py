import base64
import os
import json

from aiohttp import ClientResponse
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
from pywebpush import webpush_async, WebPushException

from config import PUBLIC_KEY_FILE, PRIVATE_KEY_FILE
from logger import logger
from schemas import NotificationResult

class NotificationManager:
    def __init__(
        self,
        private_key_file: str,
        public_key_file: str
    ):
        self.VAPID_PUBLIC_KEY, self.VAPID_PRIVATE_KEY = self.load_or_generate_vapid_keys(
            private_key_file,
            public_key_file
        )

    def to_base64_urlsafe(self, data: bytes) -> str:
        """
        Кодирует байты в URL-safe base64 строку без padding.

        Args:
            data (bytes): Данные для кодирования.

        Returns:
            str: Закодированная строка в формате base64 (URL-safe, без '=').
        """
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")

    def load_or_generate_vapid_keys(
        self,
        private_key_file: str,
        public_key_file: str
    ):
        """
        Загружает существующие VAPID ключи из файлов или генерирует новые при их отсутствии.

        Args:
            private_key_file (str): Путь к файлу приватного ключа.
            public_key_file (str): Путь к файлу публичного ключа.

        Returns:
            tuple[str, str]: Кортеж (public_key, private_key) в формате base64 URL-safe.
        """
        if os.path.exists(public_key_file) and os.path.exists(private_key_file):
            with open(public_key_file, "rb") as f:
                public_key = serialization.load_pem_public_key(f.read())
            with open(private_key_file, "rb") as f:
                private_key = serialization.load_pem_private_key(f.read(), password=None)
            logger._logger.info("✅ Использованы существующие ключи")
        else:
            logger._logger.info("🔑 Сгенерированы новые VAPID ключи...")
            # Генерация P-256 ключей
            private_key = ec.generate_private_key(ec.SECP256R1())
            public_key = private_key.public_key()

            # Сохраняем в PEM
            with open(public_key_file, "wb") as f:
                f.write(public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                ))

            with open(private_key_file, "wb") as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))

        # Конвертируем public key в raw uncompressed point для браузера
        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.X962,
            format=serialization.PublicFormat.UncompressedPoint
        )

        # private key в 32 байта
        private_int = private_key.private_numbers().private_value
        private_bytes = private_int.to_bytes(32, "big")
        pub_b64 = self.to_base64_urlsafe(public_bytes)
        priv_b64 = self.to_base64_urlsafe(private_bytes)
        return pub_b64, priv_b64

    async def notify(
        self,
        subscription_data: dict[
            str, str | bytes | dict[str, str | bytes]
        ],
        title: str,
        body: str,
        url: str = "/"
    ) -> NotificationResult:
        """
        Отправляет push-уведомление пользователю через Web Push API.

        Args:
            subscription_data (dict): Данные подписки (endpoint, keys и т.д.).
            title (str): Заголовок уведомления.
            body (str): Текст уведомления.
            url (str): URL, который откроется при клике на уведомление.

        Returns:
            NotificationResult: Ответ от push-сервера
        """
        try:
            response: ClientResponse = await webpush_async(
                subscription_info=subscription_data,
                data=json.dumps({
                    "title": title,
                    "body": body,
                    "url": url
                }),
                vapid_private_key=self.VAPID_PRIVATE_KEY,
                vapid_claims={"sub": "mailto:test@test.com"}
            )
            return NotificationResult(
                success=True,
                status_code=response.status
            )
        except WebPushException as exc:
            return NotificationResult(
                success=False,
                status_code=getattr(exc.response, "status", None)
            )

    def gen_subscription_data(
        self,
        endpoint: str,
        auth: str,
        p256dh: str
    ) -> dict:
        """
        Формирует структуру subscription_data для Web Push из отдельных параметров.

        Args:
            endpoint (str): URL endpoint устройства.
            auth (str): Ключ аутентификации (auth).
            p256dh (str): Публичный ключ клиента (p256dh).

        Returns:
            dict: Словарь subscription_data, готовый для отправки уведомлений.
        """
        return {
            "endpoint": endpoint,
            "expirationTime": None,
            "keys": {
                "auth": auth,
                "p256dh": p256dh
            }
        }


manager: NotificationManager = NotificationManager(
    public_key_file=PUBLIC_KEY_FILE,
    private_key_file=PRIVATE_KEY_FILE
)
