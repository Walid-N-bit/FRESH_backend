from fastapi import FastAPI, status, Depends, HTTPException
from app.api.v1 import files, metrics
from fastapi.security import OAuth2PasswordRequestForm
from datetime import datetime, timedelta
from app.api.models import User
from app.api.dependencies import get_user, get_current_active_user, generate_jwt
from app.api.utils import verify_password
from app.config import SECRET_KEY, ACCESS_TOKEN_EXP_MIN, TIMEZONE, _401_HEADER

# ============================================== #
# ------------- Deps and routing --------------- #
# ============================================== #

app = FastAPI(swagger_ui_parameters={"persistAuthorization": True})
app.include_router(files.router, dependencies=[Depends(get_current_active_user)])
app.include_router(metrics.router, dependencies=[Depends(get_current_active_user)])


# ============================================== #
# ---------------- Endpoints ------------------- #
# ============================================== #


@app.get("/", status_code=status.HTTP_200_OK)
def root():
    """
    root
    """
    return {"message": "OK"}


@app.get("/users/self", response_model=User)
def read_current_user(current_user: User = Depends(get_current_active_user)) -> User:
    return current_user


@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> dict[str, str]:

    db_user = get_user(form_data.username)

    # dummy password and its hashed str for extra security
    dummy = {
        "password": "fakepass12345",
        "hash": "$argon2id$v=19$m=65536,t=3,p=4$PO7xzoOMglGXVxDD9O6hyQ$K7Hpo2HavIHbPOJiucQyJj+bcB5k0O73dyOurVDaXsQ",
    }
    exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password",
        headers=_401_HEADER,
    )

    if db_user is None:
        # run fake pwd check
        verify_password(dummy["password"], dummy["hash"])
        raise exception

    elif not verify_password(form_data.password, db_user.hashed_password):
        raise exception

    # jwt generation and return
    expiration = datetime.now(TIMEZONE) + timedelta(minutes=ACCESS_TOKEN_EXP_MIN)
    payload = {"sub": db_user.username, "exp": expiration}
    access_token = generate_jwt(payload, SECRET_KEY)
    return {"access_token": access_token, "token_type": "bearer"}
