from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.client import Client


class Path(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "paths"
    __table_args__ = (
        sa.UniqueConstraint(
            "client_id", "path_identifier", name="uq_paths_client_identifier"
        ),
    )

    client_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("clients.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    path_identifier: Mapped[str] = mapped_column(sa.String(64), nullable=False)
    interface_name: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    technology: Mapped[str | None] = mapped_column(sa.String(32), nullable=True)
    source_address: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)

    client: Mapped[Client] = relationship(back_populates="paths")
