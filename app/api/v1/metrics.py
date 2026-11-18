from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder
from app.api.models import TransmissionMetric, FileNameList
import pandas as pd
from datetime import datetime, timezone
from pathlib import Path
from app.db.models import DbTransmissionMetric
from app.db.database import SessionFactory

router = APIRouter(prefix="/metrics", tags=["Metrics"])

METRICS_FOLDER = "metrics"

################################################
# GET endpoints ################################
################################################


@router.get("/", response_model=FileNameList)
def get_all_metric_records():
    # paths = Path(METRICS_FOLDER).glob("*.csv")
    # response = FileNameList(filenames=[p.name for p in paths])
    return FileNameList(filenames=["success"])


@router.get("/{filename}", response_model=list[TransmissionMetric])
def get_file_metric_records(filename: str):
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


@router.post("/", response_model=list[TransmissionMetric], status_code=201)
def create_metric_records(metrics: list[TransmissionMetric]):
    
    # convert from pydantic to sqlalchemy model
    db_metrics = [DbTransmissionMetric(**m.model_dump()) for m in metrics]

    # create records
    with SessionFactory() as session:
        session.add_all(db_metrics)
        session.flush()

        results = [TransmissionMetric.model_validate(metric) for metric in db_metrics]
        session.rollback()
        print(results)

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
