# TaskFlow API

A production-ready **Task & Project Management REST API** built with FastAPI, SQLAlchemy 2.0 (async), and PostgreSQL. Designed with clean architecture, comprehensive testing, and modern Python best practices.

[![CI](https://github.com/YOUR_USERNAME/taskflow-api/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/taskflow-api/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- **JWT Authentication** — secure auth with access + refresh tokens
- **Async SQLAlchemy 2.0** — modern ORM with async/await throughout
- **Role-Based Access** — owners and members with proper permissions
- **Resource Management** — Users, Projects, Tasks, Comments with full CRUD
- **Advanced Querying** — pagination, filtering, search, sorting
- **Validation** — strict request/response validation with Pydantic v2
- **Database Migrations** — Alembic for schema versioning
- **Comprehensive Tests** — pytest with async fixtures, ~90% coverage
- **Dockerized** — Docker + docker-compose for one-command setup
- **CI/CD** — GitHub Actions running tests, linting, and type checks
- **Auto Documentation** — interactive Swagger UI at `/docs`
- **Production-Ready** — proper logging, error handling, structured config

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI 0.110+ |
| ORM | SQLAlchemy 2.0 (async) |
| Database | PostgreSQL 16 (SQLite for tests) |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Authentication | JWT (python-jose) |
| Password Hashing | bcrypt (passlib) |
| Testing | pytest + pytest-asyncio + httpx |
| Containerization | Docker + docker-compose |
| CI/CD | GitHub Actions |
| Code Quality | ruff, mypy, pre-commit |

## Architecture

```
taskflow-api/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Settings via pydantic-settings
│   ├── database.py          # Async DB engine and session
│   ├── core/                # Shared utilities
│   │   ├── security.py      # JWT and password hashing
│   │   ├── exceptions.py    # Custom exception classes
│   │   └── pagination.py    # Pagination helpers
│   ├── models/              # SQLAlchemy ORM models
│   ├── schemas/             # Pydantic schemas (DTOs)
│   ├── api/
│   │   ├── deps.py          # Dependency injection
│   │   └── v1/              # API v1 routers
│   └── services/            # Business logic layer
├── tests/                   # Pytest test suite
├── alembic/                 # Database migrations
├── docker-compose.yml
├── Dockerfile
└── pyproject.toml
```

The codebase follows a **layered architecture** that separates concerns:

- **API layer** (`app/api/`) — handles HTTP requests, validation, dependency injection
- **Service layer** (`app/services/`) — business logic, isolated from HTTP concerns
- **Data layer** (`app/models/`) — database models and queries
- **Schema layer** (`app/schemas/`) — request/response contracts

## Quick Start

### Option 1: Docker (recommended)

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/taskflow-api.git
cd taskflow-api

# Copy environment template
cp .env.example .env

# Start everything (API + PostgreSQL)
docker-compose up --build

# API is now running at http://localhost:8000
# Interactive docs: http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database URL

# Run migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload

# API: http://localhost:8000
```

## API Overview

After starting the server, visit `http://localhost:8000/docs` for the interactive Swagger UI.

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/auth/register` | Create a new user account |
| `POST` | `/api/v1/auth/login` | Login and receive JWT tokens |
| `POST` | `/api/v1/auth/refresh` | Refresh access token |
| `GET`  | `/api/v1/auth/me` | Get current user profile |

### Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`    | `/api/v1/projects` | List user's projects (paginated) |
| `POST`   | `/api/v1/projects` | Create a new project |
| `GET`    | `/api/v1/projects/{id}` | Get project details |
| `PATCH`  | `/api/v1/projects/{id}` | Update project |
| `DELETE` | `/api/v1/projects/{id}` | Delete project |

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`    | `/api/v1/projects/{project_id}/tasks` | List tasks (filterable) |
| `POST`   | `/api/v1/projects/{project_id}/tasks` | Create a task |
| `GET`    | `/api/v1/tasks/{id}` | Get task details |
| `PATCH`  | `/api/v1/tasks/{id}` | Update task |
| `DELETE` | `/api/v1/tasks/{id}` | Delete task |
| `POST`   | `/api/v1/tasks/{id}/comments` | Add a comment |

### Example: Creating a Task

```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "demo@example.com", "password": "SecurePass123", "full_name": "Demo User"}'

# 2. Login
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "demo@example.com", "password": "SecurePass123"}' | jq -r .access_token)

# 3. Create a project
PROJECT_ID=$(curl -X POST http://localhost:8000/api/v1/projects \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "My First Project", "description": "Learning FastAPI"}' | jq -r .id)

# 4. Create a task
curl -X POST http://localhost:8000/api/v1/projects/$PROJECT_ID/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Write tests", "priority": "high", "status": "todo"}'
```

## Testing

```bash
# Run all tests with coverage
pytest --cov=app --cov-report=term-missing

# Run only fast tests
pytest -m "not slow"

# Run a specific test file
pytest tests/test_auth.py -v
```

The test suite uses an in-memory SQLite database for fast, isolated runs.

## Code Quality

```bash
# Lint
ruff check app tests

# Format
ruff format app tests

# Type check
mypy app
```

Pre-commit hooks are configured in `.pre-commit-config.yaml` and will run these automatically before each commit.

## Database Migrations

```bash
# Create a new migration after model changes
alembic revision --autogenerate -m "describe your change"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1
```

## Configuration

All configuration is done via environment variables. See `.env.example` for the full list. Key variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | required |
| `JWT_SECRET_KEY` | Secret for signing JWTs | required |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Access token TTL | 30 |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token TTL | 7 |
| `ENVIRONMENT` | dev / staging / production | dev |
| `LOG_LEVEL` | logging level | INFO |

## Deployment

The project includes a production-ready `Dockerfile` using multi-stage builds. Deploy to any container platform:

- **Render / Railway / Fly.io** — push the repo, set env vars, done
- **AWS ECS / Google Cloud Run** — use the included Dockerfile
- **VPS** — use the docker-compose.yml as a starting point

## Roadmap

- [ ] Email notifications via background tasks (Celery + Redis)
- [ ] WebSocket support for real-time updates
- [ ] File attachments on tasks (S3 integration)
- [ ] Full-text search with PostgreSQL `tsvector`
- [ ] Rate limiting middleware
- [ ] OAuth2 social login (Google, GitHub)

## License

MIT — see [LICENSE](LICENSE) for details.

## Author

Built as a portfolio project to demonstrate production-grade Python backend development.
