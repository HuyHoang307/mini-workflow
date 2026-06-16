# Mini Workflows

A FastAPI + SQLModel + SQLite application managed with [uv](https://github.com/astral-sh/uv).

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (fast Python package manager)

## Setup

```bash
# Install dependencies (creates .venv automatically)
uv sync

# Activate the virtual environment
source .venv/bin/activate
```

## Running the app

```bash
# Development server with auto-reload
uv run uvicorn app.main:app --reload

# Or with the script defined in pyproject.toml (if added)
uv run fastapi dev app/main.py
```

The API will be available at `http://127.0.0.1:8000`.

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

## Code formatting

```bash
# Format code with black
uv run black .

# Lint with ruff
uv run ruff check .
```

## Project structure

```
mini-workflows/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI application entry
│   ├── config.py          # Settings via pydantic-settings
│   ├── database.py        # SQLModel engine & session
│   ├── models.py          # Database models
│   └── routers/
│       ├── __init__.py
│       ├── health.py      # Health check
│       └── workflows.py   # Example CRUD endpoints
├── pyproject.toml         # Project configuration
├── .python-version        # Pinned Python version
└── README.md
```

## Database

SQLite database file is created at `./data/app.db` on first run. The schema is auto-generated from SQLModel definitions on application startup.

## API Endpoints

| Method | Path                  | Description                |
| ------ | --------------------- | -------------------------- |
| GET    | `/`                   | Root welcome message       |
| GET    | `/health`             | Health check               |
| POST   | `/workflows/`         | Create a new workflow      |
| GET    | `/workflows/`         | List all workflows         |
| GET    | `/workflows/{id}`     | Get a single workflow      |
| PATCH  | `/workflows/{id}`     | Update a workflow          |
| DELETE | `/workflows/{id}`     | Delete a workflow          |
