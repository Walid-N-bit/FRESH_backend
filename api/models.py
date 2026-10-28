from pydantic import BaseModel
from typing import Literal
from datetime import datetime


class Metrics(BaseModel):
    filename: str
    size: int
    send_time: datetime | None = None
    recv_time: datetime | None = None
    rtt_time: int | None = None
    transmission_method: Literal["5G", "4G", "NB-IoT", "LTE-M"] | None = None
