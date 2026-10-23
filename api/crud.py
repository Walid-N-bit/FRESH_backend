from fastapi import File, UploadFile
from pathlib import Path
import pandas as pd

def save_file(path:str, data:bytes):
    with open(path, "wb") as f:
        f.write(data)

async def save_uploadfile(file:UploadFile, folder:str):
    Path(folder).mkdir(parents=True, exist_ok=True)
    full_path = f"{folder}/{file.filename}"
    f = await file.read()
    save_file(full_path, f)

