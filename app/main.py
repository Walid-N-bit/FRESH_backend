from typing import Annotated
from fastapi import FastAPI, APIRouter, UploadFile, Header
from api.crud import save_uploadfile, init_csv, update_csv
from api.models import Metrics, FileMetadata, FileNameList
import pandas as pd
from datetime import datetime
from pathlib import Path
from api.utils import fancy_print, metrics_to_dataframe
import json
from api.v1 import files, metrics

app = FastAPI()
app.include_router(files.router)
app.include_router(metrics.router)

################################################
# GET endpoints ################################
################################################


@app.get("/")
def root():
    """
    root
    """
    return {"message": "OK"}


# @app.get("/metrics", response_model=FileNameList)
# def get_csv_filenames():
#     paths = Path(METRICS_FOLDER).glob("*.csv")
#     response = FileNameList(filenames=[p.name for p in paths])
#     return response


# @app.get("/metrics/{filename}", response_model=list[Metrics])
# def get_csv_data(filename: str):
#     data = {}
#     paths = Path(METRICS_FOLDER).glob("*.csv")
#     for p in paths:
#         if p.name == filename:
#             df = pd.read_csv(p)
#             data = df.astype(object).where(pd.notna(df), None).to_dict("records")

#     response = [Metrics.model_validate(d) for d in data]
#     print(response)
#     return response


# ################################################
# # POST endpoints ###############################
# ################################################

# @app.post("/files", response_model=list[FileMetadata])
# async def create_files(files: list[UploadFile]) -> list[FileMetadata]:
#     """
#     upload multiple files
#     Request:
#     Content-Type: multipart/form-data
#     Content-Disposition: form-data; name="files"; filename="<filename>"
#     """

#     resp = []
#     for f in files:
#         await save_uploadfile(f, DATA_FOLDER)
#         meta = FileMetadata(filename=f.filename, size=f.size, type=f.content_type)
#         resp.append(meta)

#     return resp


# @app.post("/metrics")
# async def create_metrics(metrics: list[Metrics]):
#     path = METRICS_FOLDER + f'/{datetime.now().strftime("%d-%b-%Y")}.csv'
#     df = metrics_to_dataframe(metrics)
#     init_csv(path, df)

#     return metrics


# ################################################
# # PUT endpoints ################################
# ################################################


# ################################################
# # DELETE endpoints #############################
# ################################################
