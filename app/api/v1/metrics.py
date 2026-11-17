from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder
from api.models import TransmissionMetric, FileNameList
import pandas as pd
from datetime import datetime, timezone
from pathlib import Path
from db.models import DbTransmissionMetric
from db.database import create_records, get_records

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


@router.get("/{filename}", response_model=list[TransmissionMetric])
def get_csv_data(filename: str):
    # data = {}
    # paths = Path(METRICS_FOLDER).glob("*.csv")
    # for p in paths:
    #     if p.name == filename:
    #         df = pd.read_csv(p)
    #         data = df.astype(object).where(pd.notna(df), None).to_dict("records")

    # response = [TransmissionMetric.model_validate(d) for d in data]
    # print(response)
    return


################################################
# POST endpoints ###############################
################################################


@router.post("/", response_model=list[TransmissionMetric])
def create_metrics(metrics: list[TransmissionMetric]):
    # get file_ids for the response
    files_ids = [m.file_id for m in metrics]

    # convert from pydantic to sqlalchemy model
    db_metrics = [DbTransmissionMetric(**m.model_dump()) for m in metrics]
    create_records(db_metrics)

    records = get_records(DbTransmissionMetric)

    filtered_records = [
        TransmissionMetric.model_validate(rec)
        for rec in records
        if TransmissionMetric.model_validate(rec).file_id in files_ids
    ]

    return filtered_records


################################################
# PUT endpoints ################################
################################################


@router.put("/{filename}")
async def edit_metrics(filename: str, metrics: TransmissionMetric):
    """
    edit one row of metrics data
    """
    # path = METRICS_FOLDER + f"/{filename}"
    # df = pd.read_csv(path)
    # df.loc[df.astype(object).filename == metrics.filename] = pd.DataFrame(
    #     [jsonable_encoder(metrics)]
    # )
    # print(df)
    return metrics


################################################
# DELETE endpoints #############################
################################################
