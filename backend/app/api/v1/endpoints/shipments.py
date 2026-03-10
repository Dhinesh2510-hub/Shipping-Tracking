from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from uuid import UUID

from app.database import get_db
from app.models import models
from app.schemas import shipment as schemas
from app.api import deps
from app.adapters.factory import AdapterFactory

router = APIRouter()

@router.get("/providers", response_model=List[schemas.Provider])
def read_providers(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Retrieve active courier providers"""
    return db.query(models.CourierProvider).filter(models.CourierProvider.is_active == True).all()

@router.post("/", response_model=schemas.Shipment)
def create_shipment(
    *,
    db: Session = Depends(get_db),
    shipment_in: schemas.ShipmentCreate,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Create new shipment and fetch initial status"""
    # Check if provider exists
    provider = db.query(models.CourierProvider).filter(models.CourierProvider.code == shipment_in.provider_code.upper()).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Courier provider not found")
    
    # 1. Create shipment record
    shipment = models.Shipment(
        tracking_number=shipment_in.tracking_number,
        provider_id=provider.id,
        user_id=current_user.id,
        product_id=shipment_in.product_id,
        origin=shipment_in.origin,
        destination=shipment_in.destination,
        customer_email=shipment_in.customer_email,
        customer_phone=shipment_in.customer_phone,
        ordered_at=shipment_in.ordered_at,
        estimated_delivery=shipment_in.estimated_delivery,
        status="pending"
    )
    db.add(shipment)
    db.commit()
    db.refresh(shipment)
    
    # 2. Fetch initial status using adapter
    try:
        adapter = AdapterFactory.get_adapter(provider.code)
        if not adapter.validate_tracking_number(shipment.tracking_number):
             # We still save it, but maybe mark as invalid? For now just proceed
             pass
        
        tracking_data = adapter.track_shipment(shipment.tracking_number)
        
        # Update shipment with current status
        shipment.status = tracking_data["status"]
        if tracking_data.get("estimated_delivery"):
            shipment.estimated_delivery = tracking_data["estimated_delivery"]
        
        # Save events
        for event_data in tracking_data.get("events", []):
            event = models.ShipmentEvent(
                shipment_id=shipment.id,
                status=event_data["status"],
                location=event_data.get("location"),
                description=event_data.get("description"),
                timestamp=event_data.get("timestamp")
            )
            db.add(event)
        
        db.commit()
        db.refresh(shipment)
        
    except Exception as e:
        # Log error but don't fail the request, cleanup might be needed
        print(f"Error fetching initial status: {e}")
    
    return shipment

@router.get("/", response_model=List[schemas.Shipment])
def read_shipments(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    q: str = None,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Retrieve shipments with optional search query"""
    query = db.query(models.Shipment).options(joinedload(models.Shipment.provider))
    
    # Robust role check
    user_role = str(current_user.role).lower()
    is_admin = user_role == "admin"
    
    search_term = q.strip() if q and q.strip() else None
    
    if not is_admin:
        if search_term:
            # Allow seeing own shipments OR exact tracking match
            query = query.filter(
                (models.Shipment.user_id == current_user.id) |
                (models.Shipment.tracking_number == search_term)
            )
        else:
            query = query.filter(models.Shipment.user_id == current_user.id)
        
    if search_term:
        search_pattern = f"%{search_term}%"
        query = query.filter(
            (models.Shipment.tracking_number.ilike(search_pattern)) |
            (models.Shipment.product_id.ilike(search_pattern)) |
            (models.Shipment.origin.ilike(search_pattern)) |
            (models.Shipment.destination.ilike(search_pattern))
        )
        
    shipments = query.offset(skip).limit(limit).all()
    return shipments

@router.get("/{id}", response_model=schemas.Shipment)
def read_shipment(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Get shipment by ID"""
    shipment = db.query(models.Shipment).filter(models.Shipment.id == id).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    if current_user.role != "admin" and shipment.user_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return shipment

@router.get("/track/{tracking_number}")
def track_shipment_by_number(
    *,
    db: Session = Depends(get_db),
    tracking_number: str,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Look up a shipment by tracking number and return full details"""
    shipment = db.query(models.Shipment).filter(
        models.Shipment.tracking_number == tracking_number
    ).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    # Build rich response
    provider = db.query(models.CourierProvider).filter(
        models.CourierProvider.id == shipment.provider_id
    ).first()
    
    events = db.query(models.ShipmentEvent).filter(
        models.ShipmentEvent.shipment_id == shipment.id
    ).order_by(models.ShipmentEvent.timestamp.desc()).all()
    
    return {
        "id": str(shipment.id),
        "tracking_number": shipment.tracking_number,
        "provider_code": provider.code if provider else "UNKNOWN",
        "provider_name": provider.name if provider else "Unknown",
        "product_id": shipment.product_id,
        "origin": shipment.origin,
        "destination": shipment.destination,
        "status": shipment.status,
        "customer_email": shipment.customer_email,
        "customer_phone": shipment.customer_phone,
        "ordered_at": shipment.ordered_at.isoformat() if shipment.ordered_at else None,
        "estimated_delivery": shipment.estimated_delivery.isoformat() if shipment.estimated_delivery else None,
        "created_at": shipment.created_at.isoformat() if shipment.created_at else None,
        "updated_at": shipment.updated_at.isoformat() if shipment.updated_at else None,
        "current_lat": shipment.current_lat,
        "current_lng": shipment.current_lng,
        "origin_lat": shipment.origin_lat,
        "origin_lng": shipment.origin_lng,
        "dest_lat": shipment.destination_lat,
        "dest_lng": shipment.destination_lng,
        "events": [
            {
                "status": e.status,
                "location": e.location,
                "description": e.description,
                "timestamp": e.timestamp.isoformat() if e.timestamp else None
            }
            for e in events
        ]
    }

