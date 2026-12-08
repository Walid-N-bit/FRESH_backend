from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, JSONType, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.user import User


class ExperimentStatus:
    CREATED = "created"
    RUNNING = "running"
    STOPPED = "stopped"
    ABORTED = "aborted"


class Experiment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "experiments"

    user_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(sa.String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    status: Mapped[str] = mapped_column(
        sa.String(16), default=ExperimentStatus.CREATED, nullable=False
    )
    configuration: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    algorithm_version: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    ended_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )

    owner: Mapped[User] = relationship(back_populates="experiments")
    clients: Mapped[list[Client]] = relationship(
        back_populates="experiment", cascade="all, delete-orphan"
    )
