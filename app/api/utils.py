from typing import Iterable
from api.models import Metrics
import json
import pandas as pd


def fancy_print(txt: str):
    lines = txt.splitlines()
    l = len(max(lines))
    print(f"\n={'='*l}=\n")
    print(f" {txt} ")
    print(f"\n={'='*l}=\n")


def metrics_to_dataframe(metrics: list[Metrics]) -> pd.DataFrame:
    rows = []
    for m in metrics:
        m_json = json.loads(m.model_dump_json())
        rows.append(m_json)
    df = pd.DataFrame(rows)
    return df


