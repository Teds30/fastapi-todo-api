from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from todos.dependencies import db_dependency, user_dependency
from todos.schemas.todo import TodoRequest
from todos.services.todo import TodoService

router = APIRouter(prefix="/todos", tags=["todos"])


def get_todo_service(
    user: user_dependency,
    db: db_dependency,
) -> TodoService:
    return TodoService(user, db)


service_dependency = Annotated[TodoService, Depends(get_todo_service)]


@router.get("/", status_code=status.HTTP_200_OK)
async def read_all(service: service_dependency):
    return service.get_todos()


@router.get("/{todo_id}", status_code=status.HTTP_200_OK)
async def read_one(service: service_dependency, todo_id: int = Path(gt=0)):
    return service.get_todo(todo_id)


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_todo(service: service_dependency, todo_request: TodoRequest):
    service.create_todo(todo_request)


@router.put("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(
    service: service_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)
):
    service.update_todo(todo_id, todo_request)


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(service: service_dependency, todo_id: int = Path(gt=0)):
    service.delete_todo(todo_id)
