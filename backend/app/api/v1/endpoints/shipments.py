from typing import Any, List
import json
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from uuid import UUID

import redis

from app.database import get_db
from app.models import models
from app.schemas import shipment as schemas
from app.api import deps
from app.adapters.factory import AdapterFactory
from app.services.analytics import AnalyticsService
from app.services.blockchain_service import BlockchainService
from app.services.telemetry_service import TelemetryService
from app.services.qr_service import QRService
from app.config import settings

# Cache endpoint responses for short bursts to improve responsiveness
redis_client = redis.from_url(settings.REDIS_URL)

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
        status="in_transit" if shipment_in.current_location else "pending"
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

@router.get("/", response_model=schemas.ShipmentPagination)
def read_shipments(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    q: str = None,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Retrieve shipments with optional search query and pagination"""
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
    
    total = query.count()
    shipments = query.offset(skip).limit(limit).all()

    return {
        "items": shipments,
        "total": total,
        "skip": skip,
        "limit": limit
    }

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
    
    # [ADVANCED FEATURE] Trigger AI Delay Prediction if score is default
    if shipment.delay_risk_score == 0.0:
        AnalyticsService.predict_delay_v2(db, shipment)

    # [ADVANCED FEATURE] Generate an optimized route (A*/Dijkstra-like) if missing
    if not shipment.optimized_polyline:
        AnalyticsService.get_optimized_route(db, shipment)

@router.get("/track/{tracking_number}")
def track_shipment_by_number(
    *,
    db: Session = Depends(get_db),
    tracking_number: str,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Look up a shipment by tracking number and return full details"""
    cache_key = f"shipment:tracking:{tracking_number}"
    try:
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)
    except Exception:
        cached = None

    shipment = db.query(models.Shipment).filter(
        models.Shipment.tracking_number == tracking_number
    ).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")

    # Ensure we have an optimized route for the frontend map
    if not shipment.optimized_polyline:
        AnalyticsService.get_optimized_route(db, shipment)

    provider = db.query(models.CourierProvider).filter(
        models.CourierProvider.id == shipment.provider_id
    ).first()

    events = db.query(models.ShipmentEvent).filter(
        models.ShipmentEvent.shipment_id == shipment.id
    ).order_by(models.ShipmentEvent.timestamp.desc()).all()

    # Ensure we have a prediction for the user
    if shipment.delay_risk_score == 0.0:
        AnalyticsService.predict_delay_v2(db, shipment)

    telemetry = db.query(models.ShipmentTelemetry).filter(models.ShipmentTelemetry.shipment_id == shipment.id).order_by(models.ShipmentTelemetry.timestamp.desc()).limit(1).first()

    response = {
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
        "predicted_delivery": shipment.predicted_delivery.isoformat() if getattr(shipment, "predicted_delivery", None) else None,
        "delay_risk_score": shipment.delay_risk_score,
        "delay_reason": shipment.delay_reason,
        "created_at": shipment.created_at.isoformat() if shipment.created_at else None,
        "updated_at": shipment.updated_at.isoformat() if shipment.updated_at else None,
        "current_lat": shipment.current_lat,
        "current_lng": shipment.current_lng,
        "origin_lat": shipment.origin_lat,
        "origin_lng": shipment.origin_lng,
        "dest_lat": shipment.destination_lat,
        "dest_lng": shipment.destination_lng,
        "optimized_polyline": shipment.optimized_polyline,
        "latest_telemetry": {
            "temperature_c": telemetry.temperature_c if telemetry else None,
            "humidity_percent": telemetry.humidity_percent if telemetry else None,
            "battery_percent": telemetry.battery_percent if telemetry else None,
            "status_code": telemetry.status_code if telemetry else None,
            "timestamp": telemetry.timestamp.isoformat() if telemetry else None,
        } if telemetry else None,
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

    try:
        redis_client.set(cache_key, json.dumps(response), ex=90)
    except Exception:
        pass

    return response

@router.get("/{id}/telemetry")
def get_shipment_telemetry(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Retrieve recent IoT telemetry entries for a shipment."""
    shipment = db.query(models.Shipment).filter(models.Shipment.id == id).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    if current_user.role != "admin" and shipment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")

    telemetry_rows = db.query(models.ShipmentTelemetry).filter(
        models.ShipmentTelemetry.shipment_id == id
    ).order_by(models.ShipmentTelemetry.timestamp.desc()).limit(25).all()

    return [
        {
            "timestamp": t.timestamp.isoformat() if t.timestamp else None,
            "temperature_c": t.temperature_c,
            "humidity_percent": t.humidity_percent,
            "battery_percent": t.battery_percent,
            "status_code": t.status_code,
        }
        for t in telemetry_rows
    ]

@router.get("/{id}/blockchain")
def get_shipment_blockchain(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Fetch blockchain-style proof records for a shipment."""
    shipment = db.query(models.Shipment).filter(models.Shipment.id == id).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    if current_user.role != "admin" and shipment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")

    verification = BlockchainService.verify_chain(db, str(id))
    records = db.query(models.BlockchainRecord).filter(
        models.BlockchainRecord.shipment_id == id
    ).order_by(models.BlockchainRecord.created_at.desc()).limit(20).all()

    return {
        "verification": verification,
        "recent_records": [
            {
                "id": str(r.id),
                "previous_hash": r.previous_hash,
                "current_hash": r.current_hash,
                "payload": r.payload,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in records
        ]
    }

@router.get("/{id}/qr")
def get_shipment_qr(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Generate a QR code for a shipment tracking page"""
    shipment = db.query(models.Shipment).filter(models.Shipment.id == id).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    # Just check if it's their shipment or they are admin
    if current_user.role != "admin" and shipment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    qr_buf = QRService.generate_tracking_qr(shipment.tracking_number)
    return StreamingResponse(qr_buf, media_type="image/png")

@router.get("/{id}/qr-map")
def get_shipment_qr_map(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """Generate a QR code that links directly to CURRENT live location on Google Maps"""
    shipment = db.query(models.Shipment).filter(models.Shipment.id == id).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    if current_user.role != "admin" and shipment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    # Use current lat/lng if available, otherwise origin
    lat = shipment.current_lat if shipment.current_lat else shipment.origin_lat
    lng = shipment.current_lng if shipment.current_lng else shipment.origin_lng
    
    qr_buf = QRService.generate_direct_map_qr(lat, lng)
    return StreamingResponse(qr_buf, media_type="image/png")
@router.get("/vault/files")
def get_vault_files(
    current_user: models.User = Depends(deps.get_current_active_user)
) -> Any:
    """List all files in the secure shipment-vault"""
    from app.services.storage_service import storage_service
    
    # Check if user is admin
    if current_user.role != "admin":
         raise HTTPException(status_code=403, detail="Admin access required for vault")
    
    # 1. List session folders in 'backups/'
    sessions = storage_service.list_files("shipment-vault", "backups")
    
    all_files = []
    for session in sessions:
        if session.get('id'): # It's a folder or file with metadata
            folder_name = session['name']
            filesInFolder = storage_service.list_files("shipment-vault", f"backups/{folder_name}")
            for f in filesInFolder:
                file_path = f"backups/{folder_name}/{f['name']}"
                all_files.append({
                    "name": f['name'],
                    "session": folder_name,
                    "size": f.get('metadata', {}).get('size', 0),
                    "created_at": f.get('created_at'),
                    "url": storage_service.get_public_url("shipment-vault", file_path)
                })
    
    return all_files
