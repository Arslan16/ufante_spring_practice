from pydantic import BaseModel


class User(BaseModel):
    class UserStatuses:
        client: str = "client"
        admin: str = "admin"
    id: int
    role: str
