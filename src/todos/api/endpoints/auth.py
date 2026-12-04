from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from starlette import status

from todos.dependencies import db_dependency
from todos.schemas.auth import TokenResponse
from todos.schemas.user import CreateUserRequest, UserResponse
from todos.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

password_hash = PasswordHash.recommended()


def get_auth_service(
    db: db_dependency,
) -> AuthService:
    return AuthService(db)


service_dependency = Annotated[AuthService, Depends(get_auth_service)]


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
async def create_user(service: service_dependency, user_request: CreateUserRequest):
    return service.register_user(user_request)


@router.post("/token", status_code=status.HTTP_200_OK, response_model=TokenResponse)
async def login_for_access_token(
    service: service_dependency,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
):
    return service.login_for_access_token(form_data)
