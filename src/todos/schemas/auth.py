from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class CurrentUser(BaseModel):
    username: str
    id: int
    role: str
