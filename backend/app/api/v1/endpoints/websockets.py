from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.websocket.manager import manager
from app.api.deps import get_current_user
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import models
from app.services.security_service import SecurityService

router = APIRouter()

@router.websocket("/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(websocket, user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

@router.post("/broadcast/{user_id}")
async def broadcast_to_user(user_id: str, data: dict, db: Session = Depends(get_db)):
    """Internal endpoint for telemetry simulator to push updates"""
    
    # Advanced Feature: Anomaly Detection
    if data.get("type") == "TELEMETRY_UPDATE":
        shipment_id = data.get("shipment_id")
        new_lat = data.get("lat")
        new_lng = data.get("lng")
        
        if shipment_id and new_lat and new_lng:
            shipment = db.query(models.Shipment).filter(models.models.Shipment.id == shipment_id).first()
            if shipment:
                anomalies = SecurityService.detect_anomalies(db, shipment, new_lat, new_lng)
                if anomalies:
                    # Broadcast alert too
                    alert_data = {
                        "type": "SECURITY_ALERT",
                        "shipment_id": str(shipment_id),
                        "message": anomalies[0].description,
                        "severity": anomalies[0].severity
                    }
                    await manager.broadcast_to_user(user_id, alert_data)
                
                # Update shipment position
                shipment.current_lat = new_lat
                shipment.current_lng = new_lng
                db.add(shipment)
                db.commit()

    await manager.broadcast_to_user(user_id, data)
    return {"status": "broadcasted"}
