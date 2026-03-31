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
    title: str = Field(alias=DICT_TRANSLATIONS["title"], min_length=1)
    preview: str = Field(alias=DICT_TRANSLATIONS["preview"], min_length=1)
    text: str = Field(alias=DICT_TRANSLATIONS["text"], min_length=1)

    class Config:
        populate_by_name = True


class NewsId(BaseModel):
    id: int


class UpdateNews(BaseModel):
    id: int
    title: str = Field(min_length=1)
    preview: str = Field(min_length=1)
    text: str = Field(min_length=1)
