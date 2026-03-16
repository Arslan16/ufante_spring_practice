from pydantic import BaseModel

class CreatePlea(BaseModel):
    text: str
    type: str
