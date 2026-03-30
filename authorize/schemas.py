from enum import Enum
from typing import Annotated

from pydantic import BaseModel
from pydantic.types import StringConstraints


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


class LoginDataModel(BaseModel):
    """
    Модель данных для входа

    Attributes:
        login (str): login пользователя (Минимум 5 символов. Максимум 50)
        password (str): пароль пользователя (Минимум 5 символов)
    """
    login: Annotated[str, StringConstraints(min_length=5, max_length=50)]
    password: Annotated[str, StringConstraints(min_length=5)]
