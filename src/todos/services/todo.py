from sqlalchemy.orm import Session
from starlette import status

from todos.exceptions.base import BaseException
from todos.models import Todo
from todos.repositories.todo import TodoRepository
from todos.schemas.auth import CurrentUser
from todos.schemas.todo import TodoRequest


class TodoService:
    def __init__(self, user: CurrentUser, db: Session):
        self.user = user
        self.db = db
        self.repo = TodoRepository(db)

    @property
    def _is_admin(self) -> bool:
        return self.user.role == "admin"

    def _assert_can_access(self, todo: Todo) -> None:
        if not self._is_admin and todo.owner_id != self.user.id:
            raise BaseException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden Access",
                code="FORBIDDEN_ACCESS",
            )

    def get_todos(self, offset: int = 0, limit: int = 100) -> list[Todo]:
        owner_id = None if self._is_admin else self.user.id
        return self.repo.get_all(owner_id=owner_id, offset=offset, limit=limit)

    def get_todo(self, todo_id: int) -> Todo:
        todo = self.repo.find_or_fail(todo_id)
        self._assert_can_access(todo)
        return todo

    def create_todo(self, todo_request: TodoRequest) -> Todo:
        try:
            todo = self.repo.create(
                **todo_request.model_dump(),
                owner_id=self.user.id,
            )
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return todo

    def update_todo(self, todo_id: int, todo_request: TodoRequest) -> Todo:
        todo = self.get_todo(todo_id)
        try:
            self.repo.update(todo, **todo_request.model_dump())
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return todo

    def delete_todo(self, todo_id: int) -> None:
        todo = self.get_todo(todo_id)
        try:
            self.repo.delete(todo)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
