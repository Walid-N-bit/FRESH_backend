from fastapi import  APIRouter, UploadFile
from api.crud import save_uploadfile
from api.models import FileMetadata, FileNameList
from pathlib import Path
import os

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


@router.post("/", response_model=list[FileMetadata])
async def create_files(files: list[UploadFile]) -> list[FileMetadata]:
    """
    upload multiple files
    Request:
    Content-Type: multipart/form-data
    Content-Disposition: form-data; name="files"; filename="<filename>"
    """

    resp = []
    for f in files:
        await save_uploadfile(f, DATA_FOLDER)
        meta = FileMetadata(filename=f.filename, size=f.size, type=f.content_type)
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
