import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, JSON, Enum, Text, Float
from sqlalchemy.types import TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import enum

class GUID(TypeDecorator):
    """Platform-independent GUID type.
    Uses PostgreSQL's UUID type, otherwise uses CHAR(36), storing as stringified hex values.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            if not isinstance(value, uuid.UUID):
                value = uuid.UUID(value)
            return value

class RoleEnum(str, enum.Enum):
    ADMIN = "admin"
    BUSINESS_USER = "business_user"
    CUSTOMER = "customer"

class ShipmentStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    DELAYED = "delayed"
    CANCELLED = "cancelled"

class User(Base):
    __tablename__ = "users"
    id = Column(GUID(), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(String, default=RoleEnum.CUSTOMER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class CourierProvider(Base):
    __tablename__ = "courier_providers"
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, nullable=False)
    code = Column(String, unique=True, nullable=False) # e.g., 'FEDEX', 'DELHIVERY'
    api_key = Column(String, nullable=True)
    base_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

class Shipment(Base):
    __tablename__ = "shipments"
    id = Column(GUID(), primary_key=True, default=uuid.uuid4, index=True)
    tracking_number = Column(String, index=True, nullable=False)
    provider_id = Column(GUID(), ForeignKey("courier_providers.id"))
    user_id = Column(GUID(), ForeignKey("users.id"))
    status = Column(String, default=ShipmentStatusEnum.PENDING)
    product_id = Column(String)
    origin = Column(String)
    destination = Column(String)
    customer_email = Column(String, nullable=True)
    customer_phone = Column(String, nullable=True)
    
    # Precise Geocoding Storage
    origin_lat = Column(Float, nullable=True)
    origin_lng = Column(Float, nullable=True)
    destination_lat = Column(Float, nullable=True)
    destination_lng = Column(Float, nullable=True)
    
    # Real-time Telemetry (Live Positioning)
    current_lat = Column(Float, nullable=True)
    current_lng = Column(Float, nullable=True)
    
    ordered_at = Column(DateTime(timezone=True))
    estimated_delivery = Column(DateTime(timezone=True))
    last_polled_at = Column(DateTime(timezone=True))
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    provider = relationship("CourierProvider")
    events = relationship("ShipmentEvent", back_populates="shipment", cascade="all, delete-orphan")

    @property
    def provider_code(self):
        return self.provider.code if self.provider else None

class ShipmentEvent(Base):
    __tablename__ = "shipment_events"
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    shipment_id = Column(GUID(), ForeignKey("shipments.id"))
    status = Column(String, nullable=False)
    location = Column(String)
    description = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    raw_data = Column(JSON)

    shipment = relationship("Shipment", back_populates="events")

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"))
    shipment_id = Column(GUID(), ForeignKey("shipments.id"))
    title = Column(String)
    message = Column(Text)
    type = Column(String) # email, sms, push
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=True)
    action = Column(String)
    table_name = Column(String)
    record_id = Column(String)
    old_values = Column(JSON)
    new_values = Column(JSON)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

