"""Session factory and FastAPI database dependency."""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from app.database.connection import engine

SessionLocal = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session for the duration of a request."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
