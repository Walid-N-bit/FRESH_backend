from fastapi import APIRouter, UploadFile
from app.api.crud import save_uploadfile
from app.api.models import File, FileNameList
from pathlib import Path
import os
from typing import Annotated

router = APIRouter(prefix="/files", tags=["Files"])

DATA_FOLDER = "data"


################################################
# GET endpoints ################################
################################################


@router.get("/", response_model=FileNameList)
def get_csv_filenames():
    paths = Path(DATA_FOLDER).glob("*")
    response = FileNameList(filenames=[p.name for p in paths])
    return response


################################################
# POST endpoints ###############################
################################################


@router.post("/", response_model=list[File])
async def save_files(files: list[UploadFile]) -> list[File]:
    """
    upload multiple files
    Request:
    Content-Type: multipart/form-data
    Content-Disposition: form-data; name="files"; filename="<filename>"
    """

    resp = []
    for f in files:
        await save_uploadfile(f, DATA_FOLDER)
        meta = File(filename=f.filename, size=f.size, type=f.content_type)
        resp.append(meta)

    return resp


################################################
# PUT endpoints ################################
################################################


################################################
# DELETE endpoints #############################
################################################


@router.delete("/{filename}")
async def remove_file(filename: str):
    os.remove(DATA_FOLDER + "/" + filename)
    return {"message": f"{filename} was successfully removed"}
