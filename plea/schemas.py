from pydantic import BaseModel, Field

from .models import DICT_TRANSLATIONS

class CreatePlea(BaseModel):
    text: str = Field(alias=DICT_TRANSLATIONS["text"])
    type: str = Field(alias=DICT_TRANSLATIONS["plea_type"])
    adress: str = Field(alias=DICT_TRANSLATIONS["adress"])
    id: int | None = Field(None, alias=DICT_TRANSLATIONS["id"])

    class Config:
        populate_by_name = True


class PleaId(BaseModel):
    id: int
