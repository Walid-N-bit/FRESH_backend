from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.decision import Decision
    from app.models.reception import Reception
    from app.models.transmission import Transmission


class Update(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "updates"
    __table_args__ = (
        sa.UniqueConstraint(
            "client_id", "update_sequence", name="uq_updates_client_sequence"
        ),
    )

    client_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("clients.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    update_sequence: Mapped[int] = mapped_column(sa.BigInteger, nullable=False)
    generation_time: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    payload_size: Mapped[int] = mapped_column(sa.BigInteger, nullable=False)
    deadline_ms: Mapped[int] = mapped_column(sa.BigInteger, nullable=False)
    # Optional clock-synchronisation metadata supplied by the client.  These
    # values let offline analysis compute one-way delay instead of relying on
    # RTT as a proxy.
    clock_offset_ms: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    clock_uncertainty_ms: Mapped[float | None] = mapped_column(
        sa.Float, nullable=True
    )

    client: Mapped[Client] = relationship()
    decision: Mapped[Decision | None] = relationship(
        back_populates="update", cascade="all, delete-orphan", uselist=False
    )
    transmissions: Mapped[list[Transmission]] = relationship(
        back_populates="update", cascade="all, delete-orphan"
    )
    receptions: Mapped[list[Reception]] = relationship(
        back_populates="update", cascade="all, delete-orphan"
    )
