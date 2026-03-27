from enum import Enum
from pydantic import BaseModel, Field

from .models import DICT_TRANSLATIONS


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


class CreatePlea(BaseModel):
    text: str = Field(alias=DICT_TRANSLATIONS["text"])
    type: str = Field(alias=DICT_TRANSLATIONS["plea_type"])
    adress: str = Field(alias=DICT_TRANSLATIONS["adress"])

    class Config:
        populate_by_name = True


class PleaId(BaseModel):
    id: int


class UpdatePlea(BaseModel):
    id: int = Field(alias=DICT_TRANSLATIONS["id"])
    user_id: str = Field(alias=DICT_TRANSLATIONS["user_id"])
    plea_type: str = Field(alias=DICT_TRANSLATIONS["plea_type"])
    status: str = Field(alias=DICT_TRANSLATIONS["status"])
    adress: str = Field(alias=DICT_TRANSLATIONS["adress"])
    text: str = Field(alias=DICT_TRANSLATIONS["text"])
    dateupd: str = Field(alias=DICT_TRANSLATIONS["dateupd"])
