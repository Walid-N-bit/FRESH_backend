from pydantic import BaseModel
from typing import Literal
from datetime import datetime
from fastapi import UploadFile


class FileMetadata(BaseModel):
    filename: str | None = None
    size: int | None = None
    type: str | None = None


class Metrics(BaseModel):
    filename: str | None = None
    size: int | None = None
    send_time: datetime | None = None
    recv_time: datetime | None = None
    rtt_time: int | None = None
    transmission_method: Literal["5G", "4G", "NB-IoT", "LTE-M"] | None = None


class FileNameList(BaseModel):
    filenames: list[str] | None = None


class User(BaseModel):
    username: str
    hashed_pwd: str
    email: str | None = None
    disabled: bool = False

