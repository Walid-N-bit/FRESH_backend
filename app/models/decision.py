from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, JSONType, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.update import Update


class Decision(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "decisions"

    update_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("updates.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    decision_time: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    remaining_lifetime_ms: Mapped[int] = mapped_column(sa.BigInteger, nullable=False)
    best_path_id: Mapped[uuid.UUID | None] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("paths.id", ondelete="SET NULL"),
        nullable=True,
    )
    best_probability: Mapped[float] = mapped_column(sa.Float, nullable=False)
    selected_paths: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    path_probabilities: Mapped[dict] = mapped_column(
        JSONType, default=dict, nullable=False
    )
    path_rtt_estimates: Mapped[dict] = mapped_column(
        JSONType, default=dict, nullable=False
    )
    candidate_gains: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    history_sizes: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    decision: Mapped[str] = mapped_column(sa.String(16), nullable=False)

    update: Mapped[Update] = relationship(back_populates="decision")
