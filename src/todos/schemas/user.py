from typing import Optional

from pydantic import BaseModel, Field


class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    phone_number: str
    role: str


class UserResponse(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str
    phone_number: str
    role: str
    is_active: bool


class PasswordRequest(BaseModel):
    current_password: str = Field(min_length=4)
    new_password: str = Field(min_length=4)


class UpdateUserRequest(BaseModel):
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class GetUserByUsernameRequest(BaseModel):
    username: str = Field(min_length=1)
