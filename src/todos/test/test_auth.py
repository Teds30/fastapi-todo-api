from datetime import timedelta

import pytest
from fastapi import status
from jose import jwt

from todos.config import get_settings
from todos.dependencies.authentication import get_current_user
from todos.dependencies.database import get_db
from todos.exceptions.base import BaseException
from todos.schemas.auth import CurrentUser
from todos.services.auth import AuthService

from .utils import TestingSessionLocal, app, override_get_db

app.dependency_overrides[get_db] = override_get_db


def test_authenticate_user(test_user):
    db = TestingSessionLocal()
    auth_service = AuthService(db)

    authenticated_user = auth_service._authenticate_user(test_user.username, "test")

    assert authenticated_user is not None
    assert authenticated_user.username == test_user.username

    with pytest.raises(BaseException) as exc:
        auth_service._authenticate_user("WrongUsername", "test")

    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.value.detail == "Invalid Credentials"


def test_create_access_token(test_user):
    db = TestingSessionLocal()
    auth_service = AuthService(db)
    settings = get_settings()

    username = "testuser"
    user_id = 1
    role = "user"
    expires_delta = timedelta(days=1)

    token = auth_service._create_access_token(username, user_id, role, expires_delta)

    decoded_token = jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.algorithm],
        options={"verify_signature": False},
    )

    assert decoded_token["sub"] == username
    assert decoded_token["id"] == user_id
    assert decoded_token["role"] == role


@pytest.mark.asyncio
async def test_get_current_user(test_user):
    settings = get_settings()

    encode = {"sub": "test", "id": 1, "role": "admin"}
    token = jwt.encode(encode, settings.secret_key, algorithm=settings.algorithm)

    user = await get_current_user(token=token)
    assert user == CurrentUser(username=test_user.username, id=1, role="admin")


@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    settings = get_settings()
    encode = {"role": "user"}
    token = jwt.encode(encode, settings.secret_key, algorithm=settings.algorithm)

    with pytest.raises(BaseException) as exc:
        await get_current_user(token=token)

    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.value.detail == "Could not validate credentials"
