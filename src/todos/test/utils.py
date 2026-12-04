from sqlalchemy import StaticPool, create_engine
from sqlalchemy.orm import sessionmaker
from starlette.testclient import TestClient

from todos.main import app
from todos.models import Base
from todos.schemas.auth import CurrentUser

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
