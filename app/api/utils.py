from typing import Iterable
from app.api.models import TransmissionMetric
import json
import pandas as pd
from pwdlib import PasswordHash


def fancy_print(txt: str):
    lines = txt.splitlines()
    l = len(max(lines))
    print(f"\n={'='*l}=\n")
    print(f" {txt} ")
    print(f"\n={'='*l}=\n")


def metrics_to_dataframe(metrics: list[TransmissionMetric]) -> pd.DataFrame:
    rows = []
    for m in metrics:
        m_json = json.loads(m.model_dump_json())
        rows.append(m_json)
    df = pd.DataFrame(rows)
    return df


HASHER = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return HASHER.hash(password)


def verify_password(password: str, hashed_pwd: str) -> bool:
    return HASHER.verify(password, hashed_pwd)
