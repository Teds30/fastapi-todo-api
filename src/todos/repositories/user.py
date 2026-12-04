from sqlalchemy import select
from sqlalchemy.orm import Session

from todos.models import User
from todos.repositories import BaseRepository


class UserRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def find_by_username(self, username: str) -> User | None:
        query = select(User).where(User.username == username)
        return self.db.execute(query).scalar_one_or_none()
