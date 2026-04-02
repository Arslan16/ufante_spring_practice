from enum import Enum
from pydantic import BaseModel, Field, ConfigDict

from models import DICT_TRANSLATIONS


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


class CreateNews(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    title: str = Field(alias=DICT_TRANSLATIONS["title"], min_length=1)
    preview: str = Field(alias=DICT_TRANSLATIONS["preview"], min_length=1)
    text: str = Field(alias=DICT_TRANSLATIONS["text"], min_length=1)


class NewsId(BaseModel):
    id: int


class UpdateNews(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    title: str = Field(alias=DICT_TRANSLATIONS["title"], min_length=1)
    preview: str = Field(alias=DICT_TRANSLATIONS["preview"], min_length=1)
    text: str = Field(alias=DICT_TRANSLATIONS["text"], min_length=1)
