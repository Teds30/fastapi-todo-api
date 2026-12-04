import pytest
from pwdlib import PasswordHash
from sqlalchemy import StaticPool, create_engine, text
from sqlalchemy.orm import sessionmaker
from starlette.testclient import TestClient

from todos.main import app
from todos.models import Base, Todo, User
from todos.schemas.auth import CurrentUser

password_hash = PasswordHash.recommended()

SQLALCHEMY_DATABASE_URI = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URI,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_get_current_user():
    return CurrentUser(username="test", id=1, role="admin")


client = TestClient(app)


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
    yield user
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()
