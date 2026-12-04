from fastapi import FastAPI

from todos.api import api_router
from todos.database import engine
from todos.exceptions.handlers import register_exception_handlers
from todos.models import Base

app = FastAPI()

Base.metadata.create_all(bind=engine)


@app.get("/healthy")
def health_check():
    return {"status": "Healthy"}


app.include_router(api_router)

register_exception_handlers(app)
