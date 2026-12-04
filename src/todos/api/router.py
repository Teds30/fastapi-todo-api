from fastapi import APIRouter

from todos.api.endpoints import auth, todos, users

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(todos.router)
api_router.include_router(users.router)
