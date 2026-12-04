from fastapi import status

from todos.dependencies.authentication import get_current_user
from todos.dependencies.database import get_db
from todos.models import Todo

from .utils import (
    TestingSessionLocal,
    app,
    client,
    override_get_current_user,
    override_get_db,
)

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_admin_read_all_authenticated(test_todo):
    response = client.get("/todos")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [
        {
            "completed": False,
            "title": "Test",
            "description": "Test",
            "priority": 1,
            "owner_id": 1,
            "id": 1,
        }
    ]


def test_admin_delete_todo(test_todo):
    response = client.delete("/todos/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 1).first()
    assert model is None


def test_admin_delete_todo_not_found(test_todo):
    response = client.delete("/todos/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "error": {"code": "MODEL_NOT_FOUND", "message": "Todo not found", "status": 404}
    }
