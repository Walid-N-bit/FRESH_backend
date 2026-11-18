from pydantic import BaseModel, AwareDatetime, ConfigDict
from typing import Literal


class File(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    filename: str | None = None
    size: int | None = None
    owner_id: int | None = None


class TransmissionMetric(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    file_id: int
    size: int
    send_time: AwareDatetime
    recv_time: AwareDatetime
    rtt: float
    transmission_path: Literal["5G", "4G", "NB-IoT", "LTE-M"]


class FileNameList(BaseModel):
    filenames: list[str] | None = None


class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    username: str
    hashed_password: str
    email: str | None = None
    disabled: bool = False
