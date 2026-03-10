from fastapi import APIRouter, Depends
from app.api.v1.endpoints import login, shipments, analytics, notifications
from app.api.deps import RoleChecker
from app.core.rate_limiter import rate_limiter

api_router = APIRouter(dependencies=[Depends(rate_limiter)])
api_router.include_router(login.router, prefix="/login", tags=["login"])
api_router.include_router(shipments.router, prefix="/shipments", tags=["shipments"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
