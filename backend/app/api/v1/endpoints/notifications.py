from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models import models
from app.schemas import notification as schemas
from app.api import deps

router = APIRouter()

@router.get("/", response_model=List[schemas.Notification])
def read_notifications(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Retrieve notifications for the current user"""
    notifications = db.query(models.Notification).filter(
        models.Notification.user_id == current_user.id
    ).order_by(models.Notification.created_at.desc()).offset(skip).limit(limit).all()
    return notifications

@router.put("/{id}/read", response_model=schemas.Notification)
def mark_notification_read(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Mark a notification as read"""
    notification = db.query(models.Notification).filter(
        models.Notification.id == id,
        models.Notification.user_id == current_user.id
    ).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification

@router.post("/test/{shipment_id}")
def test_send_notification(
    shipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Test notification - manually trigger shipment notification (Admin/Testing only)"""
    shipment = db.query(models.Shipment).filter(
        models.Shipment.id == shipment_id,
        models.Shipment.user_id == current_user.id
    ).first()
    
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found or access denied")
    
    # Trigger notification task
    from app.tasks.notification_tasks import send_shipment_notification
    send_shipment_notification.delay(str(shipment.id))
    
    return {
        "status": "success",
        "message": f"Notification queued for shipment {shipment.tracking_number}",
        "shipment_id": str(shipment.id),
        "tracking_number": shipment.tracking_number
    }

@router.delete("/clear-all", response_class=Response)
def clear_all_notifications(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Delete all notifications for the current user"""
    db.query(models.Notification).filter(
        models.Notification.user_id == current_user.id
    ).delete()
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
