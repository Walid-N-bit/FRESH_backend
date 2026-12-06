from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder
from app.api.models import TransmissionMetric, FileNameList

import pandas as pd
from datetime import datetime, timezone
from pathlib import Path

from app.db.models import DbTransmissionMetric, DbFile
from app.db.database import SessionFactory

from sqlalchemy import select

router = APIRouter(prefix="/metrics", tags=["Metrics"])

METRICS_FOLDER = "metrics"

################################################
# GET endpoints ################################
################################################


@router.get("/", response_model=list[TransmissionMetric])
def get_all_metric_records():
    with SessionFactory.begin() as session:
        metrics = session.scalars(select(DbTransmissionMetric)).all()
        result = [TransmissionMetric.model_validate(met) for met in metrics]
    return result


@router.get("/{file_id}", response_model=TransmissionMetric)
def get_file_metric_record(file_id: int):
    with SessionFactory.begin() as session:
        metric = session.scalar(
            select(DbTransmissionMetric).where(DbTransmissionMetric.file_id == file_id)
        )
        result = TransmissionMetric.model_validate(metric)
    return result


################################################
# POST endpoints ###############################
################################################


@router.post("/", response_model=list[TransmissionMetric], status_code=201)
def create_metric_records(metrics: list[TransmissionMetric]):

    # convert from pydantic to sqlalchemy model
    db_metrics = [DbTransmissionMetric(**m.model_dump()) for m in metrics]

    # create records
    with SessionFactory() as session:

        session.add_all(db_metrics)
        session.flush()

        results = [TransmissionMetric.model_validate(metric) for metric in db_metrics]

        print(f"{'='*50}")
        print(f"{results= }")
        print(f"{'='*50}")

        session.rollback()

    return results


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
