from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from starlette import status

from todos.exceptions.base import BaseException
from todos.models import User
from todos.repositories.user import UserRepository
from todos.schemas.auth import CurrentUser
from todos.schemas.user import PasswordRequest, UpdateUserRequest

password_hash = PasswordHash.recommended()


class UserService:
    def __init__(self, user: CurrentUser, db: Session):
        self.user = user
        self.db = db
        self.repo = UserRepository(db)

    def get_current_user(self) -> User:
        user_model = self.repo.find_or_fail(self.user.id)
        return user_model

    def change_password(self, password_request: PasswordRequest) -> None:
        user_model = self.get_current_user()

        if not password_hash.verify(
            password_request.current_password, user_model.hashed_password
        ):
            raise BaseException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid password",
                code="INVALID_PASSWORD",
            )

        try:
            self.repo.update(
                user_model,
                hashed_password=password_hash.hash(password_request.new_password),
            )

            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def update_user(self, update_request: UpdateUserRequest) -> User:
        user_model = self.get_current_user()
        try:
            self.repo.update(
                user_model, **update_request.model_dump(exclude_unset=True)
            )
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return user_model
