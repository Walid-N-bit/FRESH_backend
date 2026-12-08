from __future__ import annotations

import logging
from time import perf_counter

from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.router import api_router
from app.config import settings
from app.database.session import get_db
from app.schemas.user import Token
from app.services.user_service import authenticate_user
from app.utils.security import create_access_token

logger = logging.getLogger(__name__)

app = FastAPI(
    title="FRESH Backend",
    description=(
        "Experimental platform for FRESH transmission experiments: experiment "
        "management, application-data reception and measurement persistence."
    ),
    version="0.1.0",
    swagger_ui_parameters={"persistAuthorization": True},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    started = perf_counter()
    response = await call_next(request)
    elapsed_ms = (perf_counter() - started) * 1000
    logger.info(
        "%s %s -> %s (%.1f ms)",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    logger.warning("Database integrity error on %s: %s", request.url.path, exc)
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "The request conflicts with existing data"},
    )


@app.get("/", tags=["Meta"])
def root() -> dict[str, str]:
    return {"message": "OK", "service": "fresh-backend"}


@app.get("/health", tags=["Meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/token", response_model=Token, tags=["Users"], include_in_schema=False)
def login_alias(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    """Backwards-compatible alias for ``POST /users/login``."""
    user = authenticate_user(db, form_data.username, form_data.password)
    return Token(access_token=create_access_token(str(user.id)))
