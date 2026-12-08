"""Database engine creation."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from app.config import settings


def build_engine(url: str | None = None, *, echo: bool | None = None) -> Engine:
    database_url = url or settings.DATABASE_URL
    kwargs: dict = {
        "echo": settings.DB_ECHO if echo is None else echo,
        "pool_pre_ping": True,
    }
    if database_url.startswith("sqlite"):
        # Required for TestClient / multi-threaded tests against SQLite.
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(database_url, **kwargs)


engine = build_engine()
