from fastapi import FastAPI, UploadFile
from api.crud import save_uploadfile
import pandas as pd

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

################################################
# POST endpoints ###############################
################################################

@app.post("/upload")
async def upload_file(file: UploadFile):
    """
    upload one file
    Request:
    Content-Type: multipart/form-data
    Content-Disposition: form-data; name="file"; filename="<filename>"
    """
    await save_uploadfile(file, DATA_FOLDER)
    resp = {"name": file.filename, "size": file.size, "type": file.content_type}
    print(resp)
    return resp

@app.post("/upload_many")
async def upload_many_files(files: list[UploadFile]):
    """
    upload multiple files
    Request:
    Content-Type: multipart/form-data
    Content-Disposition: form-data; name="files"; filename="<filename>"
    """
    resp = []
    for i, f in enumerate(files):
        await save_uploadfile(f, DATA_FOLDER)
        resp.append({i: {"name": f.filename, "size": f.size, "type": f.content_type}})
    return resp

@app.post('/rtt/{filename}')
async def write_metrics(filename):
    print()

################################################
# PUT endpoints ################################
################################################


################################################
# DELETE endpoints #############################
################################################
