from pydantic import BaseModel, AwareDatetime
from typing import Literal


class File(BaseModel):
    filename: str | None = None
    size: int | None = None
    type: str | None = None


class TransmissionMetric(BaseModel):
    file_id: int
    size: int
    send_time: AwareDatetime
    recv_time: AwareDatetime
    rtt: float
    transmission_path: Literal["5G", "4G", "NB-IoT", "LTE-M"]


class FileNameList(BaseModel):
    filenames: list[str] | None = None


class User(BaseModel):
    username: str
    hashed_pwd: str
    email: str | None = None
    disabled: bool = False
