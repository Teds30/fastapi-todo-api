from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from todos.config import get_settings
from todos.exceptions.base import BaseException
from todos.schemas.auth import CurrentUser

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_bearer)],
) -> CurrentUser:
    settings = get_settings()

    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
    except JWTError:
        raise BaseException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )

    username: str = payload.get("sub")
    user_id: int = payload.get("id")
    user_role: str = payload.get("role")

    if username is None or user_id is None or user_role is None:
        raise BaseException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )

    return CurrentUser(username=username, id=user_id, role=user_role)


user_dependency = Annotated[CurrentUser, Depends(get_current_user)]
