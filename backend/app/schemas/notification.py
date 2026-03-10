from typing import Optional
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class NotificationBase(BaseModel):
    title: str
    message: str
    type: str # in_app, email, whatsapp
    is_read: bool = False

class NotificationCreate(NotificationBase):
    user_id: UUID
    shipment_id: Optional[UUID] = None

class Notification(NotificationBase):
    id: UUID
    user_id: UUID
    shipment_id: Optional[UUID] = None
    created_at: datetime

    class Config:
        from_attributes = True
