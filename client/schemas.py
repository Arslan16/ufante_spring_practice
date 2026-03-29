from enum import Enum
from pydantic import BaseModel


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


class Registration(BaseModel):
    login: str
    password: str
