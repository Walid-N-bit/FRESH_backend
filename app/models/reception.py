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
    from app.models.transmission import Transmission
    from app.models.update import Update


class Reception(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "receptions"

    event_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True), unique=True, index=True, nullable=False
    )
    update_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("updates.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("clients.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    transmission_id: Mapped[uuid.UUID | None] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("transmissions.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    path_id: Mapped[uuid.UUID | None] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("paths.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    path_identifier: Mapped[str] = mapped_column(sa.String(64), nullable=False)
    # Timestamp reported by the server when it received the application data.
    reception_time: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    payload_size: Mapped[int] = mapped_column(sa.BigInteger, nullable=False)
    integrity_valid: Mapped[bool | None] = mapped_column(sa.Boolean, nullable=True)
    # Backend ingestion timestamp (when the record reached persistence).
    server_received_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), default=utcnow, nullable=False
    )

    update: Mapped[Update] = relationship(back_populates="receptions")
    client: Mapped[Client] = relationship()
    transmission: Mapped[Transmission | None] = relationship(back_populates="receptions")
    path: Mapped[Path | None] = relationship()
