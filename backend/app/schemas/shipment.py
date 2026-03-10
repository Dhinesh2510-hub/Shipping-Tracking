from typing import List, Optional
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class ShipmentEventBase(BaseModel):
    status: str
    location: Optional[str] = None
    description: Optional[str] = None
    timestamp: datetime

class ShipmentEvent(ShipmentEventBase):
    id: UUID
    shipment_id: UUID

    class Config:
        from_attributes = True

class ShipmentBase(BaseModel):
    tracking_number: str
    provider_code: str # FEDEX, DELHIVERY, etc.
    origin: Optional[str] = None
    destination: Optional[str] = None
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    product_id: Optional[str] = None
    ordered_at: Optional[datetime] = None

class ShipmentCreate(ShipmentBase):
    pass

class ShipmentUpdate(BaseModel):
    status: Optional[str] = None
    estimated_delivery: Optional[datetime] = None
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None

class Shipment(ShipmentBase):
    id: UUID
    user_id: UUID
    status: str
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    origin_lat: Optional[float] = None
    origin_lng: Optional[float] = None
    dest_lat: Optional[float] = None
    dest_lng: Optional[float] = None
    estimated_delivery: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    events: List[ShipmentEvent] = []

    class Config:
        from_attributes = True

class ProviderCreate(BaseModel):
    name: str
    code: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None

class Provider(ProviderCreate):
    id: UUID
    is_active: bool

    class Config:
        from_attributes = True
