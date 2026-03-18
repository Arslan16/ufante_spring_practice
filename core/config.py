import os

AUTHORIZE_SERVICE_URL: str = os.getenv("AUTHORIZE_SERVICE_URL", "http://authorize_app:8100")
"Адрес сервиса авторизации для провекри jwt"

PLEA_SERVICE_URL: str = os.getenv("PLEA_SERVICE_URL", "http://plea_app:8000")
"Адрес сервиса заявок"

SUCCESSFUL_CODE: int = 200
"Код успешного ответа по HTTP"
