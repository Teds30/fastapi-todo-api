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


def test_read_all_authenticated(test_todo):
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


def test_read_one_authenticated(test_todo):
    response = client.get("/todos/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "completed": False,
        "title": "Test",
        "description": "Test",
        "priority": 1,
        "owner_id": 1,
        "id": 1,
    }


def test_read_one_authenticated_not_found(test_todo):
    response = client.get("/todos/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "error": {"code": "MODEL_NOT_FOUND", "message": "Todo not found", "status": 404}
    }


def test_create_todo(test_todo):
    request_data = {
        "title": "New Test",
        "description": "New Test Description",
        "priority": 1,
        "completed": False,
    }

    response = client.post("/todos", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 2).first()
    assert model.title == request_data.get("title")
    assert model.description == request_data.get("description")
    assert model.priority == request_data.get("priority")
    assert model.completed == request_data.get("completed")


def test_update_todo(test_todo):
    request_data = {
        "title": "Changed Test",
        "description": "Changed Test Description",
        "priority": 1,
        "completed": False,
    }

    response = client.put("/todos/1", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 1).first()
    assert model.title == "Changed Test"


def test_update_todo_not_found(test_todo):
    request_data = {
        "title": "Changed Test",
        "description": "Changed Test Description",
        "priority": 1,
        "completed": False,
    }

    response = client.put("/todos/999", json=request_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "error": {
            "code": "MODEL_NOT_FOUND",
            "message": "Todo not found",
            "status": status.HTTP_404_NOT_FOUND,
        }
    }


def test_delete_todo(test_todo):
    response = client.delete("/todos/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 1).first()
    assert model is None


def test_delete_todo_not_found(test_todo):
    response = client.delete("/todos/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "error": {
            "code": "MODEL_NOT_FOUND",
            "message": "Todo not found",
            "status": status.HTTP_404_NOT_FOUND,
        }
    }
