# Todos API
 
A simple todo-list REST API built with FastAPI. Users can register, log in, and manage their own todos. Admins can access all todos.
 
## Purpose
 
I built this while learning FastAPI. It is a small app on purpose: its real job is to be my **boilerplate** for future projects and a way to practice the stack. It covers:
 
- CRUD operations for todos and users
- SOLID principles and Clean Architecture
- Validation with Pydantic
- SQLAlchemy (ORM) with PostgreSQL
- Alembic for database migrations
- Custom error handling with one consistent error format
- Unit tests with pytest
- Docker and GitHub Actions CI
 
## Tech stack
 
FastAPI, Uvicorn, Pydantic, SQLAlchemy, PostgreSQL, Alembic, JWT auth (python-jose), Argon2 password hashing (pwdlib), pytest, Ruff, uv, Docker.
 
## Project structure
 
Each layer has one job, and requests flow downward:
 
```
Request -> API (routes) -> Service (business logic) -> Repository (database access)
```
 
```
src/todos/
├── api/            # Routes (HTTP only)
├── services/       # Business logic
├── repositories/   # Database queries
├── models/         # SQLAlchemy models
├── schemas/        # Pydantic request/response models
├── dependencies/   # DB session, current user
├── exceptions/     # Custom errors and handlers
├── config.py       # Settings from environment variables
├── main.py         # App entry point
└── test/           # Tests
migrations/         # Alembic migrations
```
 
## Getting started
 
You need Docker. OpenSSL is optional but recommended for generating secrets.
 
**1. Create your `.env` file**
 
```bash
cp .env.example .env
```
 
**2. Generate secrets and paste them into `.env`**
 
Using OpenSSL (recommended):
 
```bash
openssl rand -hex 32   # use for SECRET_KEY
openssl rand -hex 16   # use for POSTGRES_PASSWORD
```
 
Without OpenSSL, any long random string works. Avoid special characters in the database password, since it is used inside a connection URL.
 
Docker overrides `DATABASE_URL` for you, so you can ignore it unless you run the app outside Docker.
 
**3. Start the app**
 
```bash
docker compose up --build
```
 
- API: http://localhost:8000
- Docs (Swagger UI): http://localhost:8000/docs
 
Never commit `.env`. Only `.env.example` belongs in git.
 
## API endpoints
 
| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/healthy` | No | Health check |
| POST | `/auth/` | No | Register |
| POST | `/auth/token` | No | Log in and get a JWT |
| GET | `/user/` | Yes | Get current user |
| PUT | `/user/` | Yes | Update current user |
| PUT | `/user/password` | Yes | Change password |
| GET | `/todos/` | Yes | List todos |
| GET | `/todos/{todo_id}` | Yes | Get one todo |
| POST | `/todos/` | Yes | Create a todo |
| PUT | `/todos/{todo_id}` | Yes | Update a todo |
| DELETE | `/todos/{todo_id}` | Yes | Delete a todo |
 
Log in at `/auth/token`, then send the token as `Authorization: Bearer <token>`. In Swagger UI, use the **Authorize** button.
 
Regular users only see their own todos. Admins see all of them.
 
## Error format
 
Every error returns the same JSON shape:
 
```json
{
  "error": {
    "message": "Todo not found",
    "code": "MODEL_NOT_FOUND",
    "status": 404
  }
}
```
 
Validation errors return `422` with `VALIDATION_ERROR`, and unexpected errors return `500` with `INTERNAL_ERROR`.
 
## Tests and code quality
 
```bash
uv run pytest
uv run ruff check .
uv run ruff format .
```
 
Tests use a SQLite database and a fake logged-in user, set up with FastAPI dependency overrides. `SECRET_KEY` and `DATABASE_URL` must be set (from `.env` or the environment). GitHub Actions runs lint, tests, and a Docker build on every push and pull request.
 