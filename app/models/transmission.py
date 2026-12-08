from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.path import Path
    from app.models.reception import Reception
    from app.models.update import Update


class Transmission(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "transmissions"

    event_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True), unique=True, index=True, nullable=False
    )
    update_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("updates.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    path_id: Mapped[uuid.UUID | None] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("paths.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    # Retained even when the path cannot be resolved to a registered path.
    path_identifier: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    transmission_time: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    payload_size: Mapped[int] = mapped_column(sa.BigInteger, nullable=False)
    status: Mapped[str | None] = mapped_column(sa.String(32), nullable=True)
    # Backend ingestion timestamp.
    server_received_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), default=utcnow, nullable=False
    )

    update: Mapped[Update] = relationship(back_populates="transmissions")
    path: Mapped[Path | None] = relationship()
    receptions: Mapped[list[Reception]] = relationship(back_populates="transmission")
