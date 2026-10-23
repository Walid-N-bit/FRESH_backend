from sqlalchemy import ForeignKey, String, Integer, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import datetime


class FileMeta(DeclarativeBase):
    __tablename__ = "file_metadata"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(20))
    size: Mapped[int] = mapped_column(Integer)

class Metric(DeclarativeBase):
    __tablename__="transmission_metrics"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    send_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    recv_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    round_trip_time: Mapped[int | None] = mapped_column(Integer, nullable=True)
