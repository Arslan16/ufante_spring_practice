from pydantic import BaseModel


class PleaType(BaseModel):
    plea_type: str
