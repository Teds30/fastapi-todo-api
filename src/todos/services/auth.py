from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette import status

from todos.config import get_settings
from todos.exceptions.base import BaseException
from todos.models import User
from todos.repositories import UserRepository
from todos.schemas.auth import TokenResponse
from todos.schemas.user import CreateUserRequest

password_hash = PasswordHash.recommended()


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    def _authenticate_user(self, username: str, password: str) -> User:
        user = self.repo.find_by_username(username)
        if user is None or not password_hash.verify(password, user.hashed_password):
            raise BaseException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Credentials",
                code="INVALID_CREDENTIALS",
            )
        return user

    @staticmethod
    def _create_access_token(
        username: str, user_id: int, role: str, expires_delta: timedelta
    ) -> str:
        settings = get_settings()
        expires = datetime.now(timezone.utc) + expires_delta
        encode = {"sub": username, "id": user_id, "exp": expires, "role": role}

        return jwt.encode(encode, settings.secret_key, algorithm=settings.algorithm)

    def login_for_access_token(
        self, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
    ) -> TokenResponse:
        user = self._authenticate_user(form_data.username, form_data.password)

        token = self._create_access_token(
            user.username, user.id, user.role, timedelta(minutes=20)
        )

        return TokenResponse(access_token=token, token_type="bearer")

    def register_user(self, user_request: CreateUserRequest) -> User:
        try:
            query = select(User).where(
                (User.username == user_request.username)
                | (User.email == user_request.email)
            )
            existing_user = self.db.execute(query).scalars().one_or_none()
            if existing_user is not None:
                raise BaseException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="The username or email is already taken",
                    code="ACCOUNT_ALREADY_REGISTERED",
                )

            created_user = self.repo.create(
                **user_request.model_dump(exclude={"password"}, exclude_unset=True),
                hashed_password=password_hash.hash(user_request.password),
            )

            self.db.commit()

            return created_user
        except Exception:
            self.db.rollback()
            raise
