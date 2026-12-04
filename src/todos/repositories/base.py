from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from todos.exceptions.model_not_found import ModelNotFound
from todos.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: type[ModelType], db: Session):
        self.model = model
        self.db = db

    def find_or_fail(self, id: int) -> ModelType:
        instance = self.get_by_id(id)
        if instance is None:
            raise ModelNotFound(self.model)
        return instance

    def get_by_id(self, id: int) -> ModelType | None:
        return self.db.get(self.model, id)

    def get_all(
        self, offset: int = 0, limit: int = 100
    ) -> list[ModelType] | list[None]:
        query = select(self.model).offset(offset).limit(limit)
        return list(self.db.execute(query).scalars().all())

    def create(self, **kwargs) -> ModelType:
        instance = self.model(**kwargs)
        self.db.add(instance)
        self.db.flush()
        self.db.refresh(instance)
        return instance

    def update(self, instance: ModelType, **kwargs) -> ModelType:
        for key, value in kwargs.items():
            setattr(instance, key, value)
        self.db.flush()
        self.db.refresh(instance)
        return instance

    def delete(self, instance: ModelType) -> None:
        self.db.delete(instance)
        self.db.flush()
