from fastapi import status

from todos.dependencies.authentication import get_current_user
from todos.dependencies.database import get_db

from .utils import app, client, override_get_current_user, override_get_db

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_return_user(test_user):
    response = client.get("/user")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == test_user.username
    assert response.json()["email"] == test_user.email
    assert response.json()["first_name"] == test_user.first_name
    assert response.json()["last_name"] == test_user.last_name
    assert response.json()["role"] == test_user.role
    assert response.json()["phone_number"] == test_user.phone_number


def test_change_password(test_user):
    response = client.put(
        "/user/password",
        json={"current_password": "test", "new_password": "newpassword"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_change_password_invalid_current_password(test_user):
    response = client.put(
        "/user/password",
        json={"current_password": "incorrectpassword", "new_password": "newpassword"},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {
        "error": {
            "code": "INVALID_PASSWORD",
            "message": "Invalid password",
            "status": status.HTTP_400_BAD_REQUEST,
        }
    }


def test_update_user(test_user):
    response = client.put(
        "/user",
        json={
            "first_name": "updated first name",
            "last_name": "updated last name",
        },
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
