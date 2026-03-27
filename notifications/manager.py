import base64
import os
import json

from aiohttp import ClientResponse
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
from pywebpush import webpush_async

from .config import PUBLIC_KEY_FILE, PRIVATE_KEY_FILE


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
        # URL-safe base64 без padding
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")

    def load_or_generate_vapid_keys(
        self,
        private_key_file: str,
        public_key_file: str
    ):
        if os.path.exists(public_key_file) and os.path.exists(private_key_file):
            # читаем ключи из PEM
            with open(public_key_file, "rb") as f:
                public_key = serialization.load_pem_public_key(f.read())
            with open(private_key_file, "rb") as f:
                private_key = serialization.load_pem_private_key(f.read(), password=None)
            print("✅ Используем существующие ключи")
        else:
            print("🔑 Генерируем новые VAPID ключи...")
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
    ) -> str | ClientResponse:
        response = await webpush_async(
            subscription_info=subscription_data,
            data=json.dumps({
                "title": title,
                "body": body,
                "url": url
            }),
            vapid_private_key=self.VAPID_PRIVATE_KEY,
            vapid_claims={"sub": "mailto:test@test.com"}
        )
        return response

    def gen_subscription_data(
        self,
        endpoint: str,
        auth: str,
        p256dh: str
    ) -> dict:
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
