from sqlalchemy import Boolean, Column, ForeignKey, Integer, String

from .base import Base


class Todo(Base):
    __tablename__ = "todos"

    id: Column = Column(Integer, primary_key=True, index=True)
    title: Column = Column(String)
    description: Column = Column(String)
    priority: Column = Column(Integer)
    completed: Column = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"))
