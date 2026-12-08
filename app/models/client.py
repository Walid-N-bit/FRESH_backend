from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.experiment import Experiment
    from app.models.path import Path


class Client(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "clients"
    __table_args__ = (
        sa.UniqueConstraint("experiment_id", "client_name", name="uq_clients_experiment_name"),
    )

    experiment_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("experiments.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    client_name: Mapped[str] = mapped_column(sa.String(128), nullable=False)
    # Only a hash of the opaque client token is stored.
    client_token_hash: Mapped[str] = mapped_column(
        sa.String(64), unique=True, index=True, nullable=False
    )
    os_name: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    os_version: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    client_version: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    registered_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), default=utcnow, nullable=False
    )

    experiment: Mapped[Experiment] = relationship(back_populates="clients")
    paths: Mapped[list[Path]] = relationship(
        back_populates="client", cascade="all, delete-orphan"
    )
