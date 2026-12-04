from sqlalchemy import select
from sqlalchemy.orm import Session

from todos.models import Todo
from todos.repositories import BaseRepository


class TodoRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(Todo, db)

    def get_all(
        self,
        offset: int = 0,
        limit: int = 100,
        owner_id: int | None = None,
    ) -> list[Todo]:
        query = select(Todo).offset(offset).limit(limit)

        if owner_id is not None:
            query = query.where(Todo.owner_id == owner_id)

        return list(self.db.execute(query).scalars().all())
