from typing import Annotated

from fastapi import APIRouter, Depends, status
from pwdlib import PasswordHash

from todos.dependencies import db_dependency, user_dependency
from todos.schemas.user import PasswordRequest, UpdateUserRequest, UserResponse
from todos.services import UserService

router = APIRouter(prefix="/user", tags=["user"])


password_hash = PasswordHash.recommended()


def get_user_service(user: user_dependency, db: db_dependency) -> UserService:
    return UserService(user, db)


service_dependency = Annotated[UserService, Depends(get_user_service)]


@router.get("/", status_code=status.HTTP_200_OK, response_model=UserResponse)
async def get_user(service: service_dependency):
    return service.get_current_user()


@router.put("/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    service: service_dependency, password_request: PasswordRequest
):
    service.change_password(password_request)


@router.put("/", status_code=status.HTTP_204_NO_CONTENT)
async def update_user(service: service_dependency, user_request: UpdateUserRequest):
    service.update_user(user_request)
