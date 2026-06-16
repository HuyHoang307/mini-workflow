"""Pytest fixtures for the test suite."""

import os
import tempfile
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

# Use a temporary SQLite database for the test session.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.database import get_session  # noqa: E402
from app.main import app  # noqa: E402
from app import models  # noqa: E402, F401  (register models)


@pytest.fixture
def session() -> Generator[Session, None, None]:
    """Yield a clean in-memory database session for each test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(session: Session) -> Generator[TestClient, None, None]:
    """Yield a TestClient with the database dependency overridden."""

    def _get_session_override() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_session] = _get_session_override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
