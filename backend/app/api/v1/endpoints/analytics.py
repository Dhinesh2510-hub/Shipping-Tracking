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

@router.get("/success-rate", dependencies=[Depends(deps.RoleChecker(["admin", "business_user"]))])
def get_delivery_success_rate(db: Session = Depends(get_db)) -> Any:
    return AnalyticsService.get_delivery_success_rate(db)

@router.get("/average-delivery-time", dependencies=[Depends(deps.RoleChecker(["admin", "business_user"]))])
def get_average_delivery_time(db: Session = Depends(get_db)) -> Any:
    return AnalyticsService.get_average_delivery_time(db)

@router.get("/delay-analysis", dependencies=[Depends(deps.RoleChecker(["admin", "business_user"]))])
def get_delay_analysis(db: Session = Depends(get_db)) -> Any:
    return AnalyticsService.get_delay_analysis(db)

@router.get("/volume-trends", dependencies=[Depends(deps.RoleChecker(["admin", "business_user"]))])
def get_volume_trends(db: Session = Depends(get_db), days: int = 30) -> Any:
    return AnalyticsService.get_shipment_volume_trends(db, days)
