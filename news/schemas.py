from enum import Enum
from pydantic import BaseModel, Field

from models import DICT_TRANSLATIONS


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


class CreateNews(BaseModel):
    title: str = Field(alias=DICT_TRANSLATIONS["title"])
    preview: str = Field(alias=DICT_TRANSLATIONS["preview"])
    text: str = Field(alias=DICT_TRANSLATIONS["text"])

    class Config:
        populate_by_name = True


class NewsId(BaseModel):
    id: int


class UpdateNews(BaseModel):
    id: int = Field(alias=DICT_TRANSLATIONS["id"])
    user_id: str = Field(alias=DICT_TRANSLATIONS["user_id"])
    title: str = Field(alias=DICT_TRANSLATIONS["title"])
    preview: str = Field(alias=DICT_TRANSLATIONS["preview"])
    text: str = Field(alias=DICT_TRANSLATIONS["text"])
    dateupd: str = Field(alias=DICT_TRANSLATIONS["dateupd"])
