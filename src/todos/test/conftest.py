import pytest
from pwdlib import PasswordHash
from sqlalchemy import text

from todos.models import Todo, User

from .utils import TestingSessionLocal, engine

password_hash = PasswordHash.recommended()


@pytest.fixture
def test_todo():
    todo = Todo(
        title="Test",
        description="Test",
        priority=1,
        completed=False,
        owner_id=1,
    )
    db = TestingSessionLocal()
    db.add(todo)
    db.commit()
    db.refresh(todo)
    db.close()
    yield todo

    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos;"))
        connection.commit()


@pytest.fixture
def test_user():
    user = User(
        username="test",
        email="test",
        first_name="test",
        last_name="test",
        hashed_password=password_hash.hash("test"),
        role="admin",
        phone_number="09123456789",
    )

    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    yield user

    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()
