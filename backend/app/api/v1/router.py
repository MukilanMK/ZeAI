from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    auth,
    farms,
    knowledge,
    livestock,
    market,
    notifications,
    recommendations,
    schemes,
    users,
    voice,
    weather,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(farms.router, prefix="/farms", tags=["farms & crops"])
api_router.include_router(voice.router, prefix="/assistant", tags=["voice assistant"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(weather.router, prefix="/weather", tags=["weather"])
api_router.include_router(market.router, prefix="/market", tags=["market prices"])
api_router.include_router(schemes.router, prefix="/schemes", tags=["government schemes"])
api_router.include_router(livestock.router, prefix="/livestock", tags=["livestock"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge hub"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
