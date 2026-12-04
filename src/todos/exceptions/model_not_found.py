from starlette import status

from todos.exceptions.base import BaseException


class ModelNotFound(BaseException):
    def __init__(self, model: type):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{model.__name__} not found",
            code="MODEL_NOT_FOUND",
        )
