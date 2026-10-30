from typing import Annotated
from fastapi import APIRouter, UploadFile, Header
from fastapi.encoders import jsonable_encoder
from api.crud import save_uploadfile, init_csv, update_csv
from api.models import Metrics, FileMetadata, FileNameList
import pandas as pd
from datetime import datetime
from pathlib import Path
from api.utils import fancy_print, metrics_to_dataframe
import json

router = APIRouter(prefix="/metrics", tags=["Metrics"])

METRICS_FOLDER = "metrics"

################################################
# GET endpoints ################################
################################################


@router.get("/", response_model=FileNameList)
def get_csv_filenames():
    paths = Path(METRICS_FOLDER).glob("*.csv")
    response = FileNameList(filenames=[p.name for p in paths])
    return response


@router.get("/{filename}", response_model=list[Metrics])
def get_csv_data(filename: str):
    data = {}
    paths = Path(METRICS_FOLDER).glob("*.csv")
    for p in paths:
        if p.name == filename:
            df = pd.read_csv(p)
            data = df.astype(object).where(pd.notna(df), None).to_dict("records")

    response = [Metrics.model_validate(d) for d in data]
    print(response)
    return response


################################################
# POST endpoints ###############################
################################################


@router.post("/", response_model=list[Metrics])
async def create_metrics(metrics: list[Metrics]):
    path = METRICS_FOLDER + f'/{datetime.now().strftime("%d-%b-%Y")}.csv'
    df = metrics_to_dataframe(metrics)
    init_csv(path, df)

    return metrics


################################################
# PUT endpoints ################################
################################################


@router.put("/{filename}")
async def edit_metrics(filename: str, metrics: Metrics):
    """
    edit one row of metrics data
    """
    path = METRICS_FOLDER + f"/{filename}"
    df = pd.read_csv(path)
    df.loc[df.astype(object).filename == metrics.filename] = pd.DataFrame(
        [jsonable_encoder(metrics)]
    )
    print(df)
    return metrics


################################################
# DELETE endpoints #############################
################################################
