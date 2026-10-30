from fastapi import File, UploadFile
from pathlib import Path
import pandas as pd


def save_file(path: str, data: bytes):
    with open(path, "wb") as f:
        f.write(data)


async def save_uploadfile(file: UploadFile, folder: str):
    Path(folder).mkdir(parents=True, exist_ok=True)
    full_path = f"{folder}/{file.filename}"
    f = await file.read()
    save_file(full_path, f)


def init_csv(file_path: str, df: pd.DataFrame):
    if not Path(file_path).is_file():
        df.to_csv(file_path, index=False)


def update_csv(file_path: str, idx: dict[str, str | int], row_data: dict):
    df = pd.read_csv(file_path)
    for key, value in row_data:
        df.loc[idx, key] = value
    df.to_csv(file_path)



