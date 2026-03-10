from typing import Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.analytics import AnalyticsService
from app.api import deps

router = APIRouter()

@router.get("/courier-performance", dependencies=[Depends(deps.RoleChecker(["admin", "business_user"]))])
def get_courier_performance(db: Session = Depends(get_db)) -> Any:
    return AnalyticsService.get_courier_performance(db)

@router.get("/shipment-trends", dependencies=[Depends(deps.RoleChecker(["admin", "business_user"]))])
def get_shipment_trends(db: Session = Depends(get_db)) -> Any:
    return AnalyticsService.get_shipment_trends(db)

@router.get("/overview-stats", dependencies=[Depends(deps.RoleChecker(["admin", "business_user"]))])
def get_overview_stats(db: Session = Depends(get_db)) -> Any:
    return AnalyticsService.get_overview_stats(db)
