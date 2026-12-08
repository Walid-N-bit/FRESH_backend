from fastapi import APIRouter

from app.api.endpoints import (
    clients,
    data,
    decisions,
    experiments,
    measurements,
    paths,
    receptions,
    results,
    transmissions,
    updates,
    users,
)

api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(experiments.router)
api_router.include_router(results.router)
api_router.include_router(clients.router)
api_router.include_router(paths.router)
api_router.include_router(data.router)
api_router.include_router(measurements.router)
api_router.include_router(updates.router)
api_router.include_router(decisions.router)
api_router.include_router(transmissions.router)
api_router.include_router(receptions.router)
