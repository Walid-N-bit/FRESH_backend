from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.path import Path


class ProbeObservation(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "probe_observations"

    event_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True), unique=True, index=True, nullable=False
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("clients.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    path_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("paths.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    probe_sequence: Mapped[int] = mapped_column(sa.BigInteger, nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    received_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    rtt_ms: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    success: Mapped[bool] = mapped_column(default=False, nullable=False)
    timeout: Mapped[bool] = mapped_column(default=False, nullable=False)
    # Backend ingestion timestamp, distinct from the client timestamps.
    server_received_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), default=utcnow, nullable=False
    )

    client: Mapped[Client] = relationship()
    path: Mapped[Path] = relationship()
