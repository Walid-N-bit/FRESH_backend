from sqlalchemy import ForeignKey, Integer, String, DateTime, Float, BigInteger
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)
from datetime import datetime


class Base(DeclarativeBase):
    pass


class DbUser(Base):
    __tablename__ = "user_account"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(32), unique=True)
    email: Mapped[str | None] = mapped_column(nullable=True)
    hashed_password: Mapped[str] = mapped_column()
    disabled: Mapped[bool] = mapped_column(default=False)
    files: Mapped[list["DbFile"]] = relationship(back_populates="user")


class DbFile(Base):
    __tablename__ = "file_metadata"
    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(64))
    size: Mapped[int] = mapped_column(BigInteger)
    owner_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    user: Mapped["DbUser"] = relationship(back_populates="files")
    metric: Mapped["DbTransmissionMetric | None"] = relationship(
        back_populates="file", uselist=False
    )


class DbTransmissionMetric(Base):
    __tablename__ = "transmission_metrics"
    id: Mapped[int] = mapped_column(primary_key=True)
    size: Mapped[int] = mapped_column(BigInteger)
    send_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    recv_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    rtt: Mapped[float] = mapped_column(Float)
    transmission_path: Mapped[str] = mapped_column(String(16))
    file_id: Mapped[int] = mapped_column(ForeignKey("file_metadata.id"), unique=True)
    file: Mapped["DbFile"] = relationship(back_populates="metric")
