from fastapi import FastAPI, status
from api.v1 import files, metrics

app = FastAPI()
app.include_router(files.router)
app.include_router(metrics.router)

################################################
# GET endpoints ################################
################################################


@app.get("/", status_code=status.HTTP_200_OK)
def root():
    """
    root
    """
    return {"message": "OK"}
