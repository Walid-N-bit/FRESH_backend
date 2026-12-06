from fastapi import APIRouter, UploadFile, Depends
from app.api.crud import save_uploadfile
from app.api.models import File, FileNameList, User
from app.api.dependencies import get_current_active_user

from app.db.database import SessionFactory
from app.db.models import DbFile

from sqlalchemy import select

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


@router.get("/metadata", response_model=list[File])
def get_file_metadata_records():
    with SessionFactory.begin() as session:
        files = session.scalars(select(DbFile)).all()
        result = [File.model_validate(file) for file in files]
    return result


@router.get("/metadata/{filename}", response_model=File)
def get_file_metadata_records(filename: str):
    with SessionFactory.begin() as session:
        file = session.scalar(select(DbFile).where(DbFile.filename == filename))
        result = File.model_validate(file)
    return result


################################################
# POST endpoints ###############################
################################################


@router.post("/", response_model=list[File])
async def save_files(
    files: list[UploadFile],
    current_active_user: User = Depends(get_current_active_user),
) -> list[File]:
    """
    upload multiple files
    Request:
    Content-Type: multipart/form-data
    Content-Disposition: form-data; name="files"; filename="<filename>"
    """
    uploader_id = current_active_user.id

    metadata = []

    for f in files:
        await save_uploadfile(f, DATA_FOLDER)

        metadata.append(
            {
                "filename": f.filename,
                "size": f.size,
                "owner_id": uploader_id,
            }
        )

    # Create database records
    with SessionFactory.begin() as session:
        db_files = [DbFile(**item) for item in metadata]

        session.add_all(db_files)
        session.flush()

        result = [File.model_validate(f) for f in db_files]

    return result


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

