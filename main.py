from typing import Annotated
from fastapi import FastAPI, UploadFile, Header
from api.crud import save_uploadfile, init_csv, update_csv
from api.models import Metrics
import pandas as pd
from datetime import datetime
from pathlib import Path
from api.utils import fancy_print
import json

app = FastAPI()
DATA_FOLDER = "data"
METRICS_FOLDER = "metrics"


################################################
# GET endpoints ################################
################################################


@app.get("/")
def root():
    """
    root
    """
    return {"message": "OK"}


@app.get("/metrics")
def get_csv_files():
    try:
        paths = Path(METRICS_FOLDER).glob("*.csv")
        response = {"filenames": [p.name for p in paths]}
    except Exception as e:
        return {"Error": e}

    return response


@app.get("/metrics/{filename}")
def get_csv_files(filename: str):
    try:
        df = pd.DataFrame()
        paths = Path(METRICS_FOLDER).glob("*.csv")
        for p in paths:
            if p.name == filename:
                df = pd.read_csv(p, index_col=False).to_json(orient='records')
    except Exception as e:
        return {"Error": e}

    response = json.loads(df)
    return response
    


################################################
# POST endpoints ###############################
################################################


@app.post("/files")
async def create_files(files: list[UploadFile]):
    """
    upload multiple files
    Request:
    Content-Type: multipart/form-data
    Content-Disposition: form-data; name="files"; filename="<filename>"
    """
    resp = []
    try:
        for i, f in enumerate(files):
            await save_uploadfile(f, DATA_FOLDER)
            resp.append(
                {i: {"name": f.filename, "size": f.size, "type": f.content_type}}
            )
    except Exception as e:
        return {"Error": e}
    return resp


@app.post("/metrics")
async def create_metrics(metrics: list[Metrics]):
    path = (
        METRICS_FOLDER + f'/{datetime.now().strftime("%d-%b-%Y")}.csv'
    )
    rows = []
    for m in metrics:
        m_json = json.loads(m.model_dump_json())
        rows.append(m_json)
    df = pd.DataFrame(rows)

    try:
        init_csv(path, df)
    except Exception as e:
        return {"Error": e}
    return metrics


################################################
# PUT endpoints ################################
################################################


################################################
# DELETE endpoints #############################
################################################
