"""
NGO Request, Notification, and BlockchainRecord models.
"""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Enum, Text, ForeignKey
from app.database import Base


class UrgencyLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Request(Base):
    __tablename__ = "requests"

    id = Column(Integer, primary_key=True, index=True)
    ngo_id = Column(Integer, ForeignKey("ngos.id"), nullable=False, index=True)
    resource_needed = Column(String(50), nullable=False)  # ResourceType value
    urgency = Column(Enum(UrgencyLevel), default=UrgencyLevel.MEDIUM)
    quantity = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    is_emergency = Column(Boolean, default=False)
    is_fulfilled = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class NotificationType(str, enum.Enum):
    DONATION_ACCEPTED = "donation_accepted"
    PICKUP_SCHEDULED = "pickup_scheduled"
    DELIVERY_COMPLETED = "delivery_completed"
    EMERGENCY_REQUEST = "emergency_request"
    NGO_VERIFIED = "ngo_verified"
    NGO_REJECTED = "ngo_rejected"
    GENERAL = "general"
    FRAUD_ALERT = "fraud_alert"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    type = Column(Enum(NotificationType), default=NotificationType.GENERAL)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    data = Column(Text, nullable=True)  # JSON extra payload
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class BlockchainRecord(Base):
    __tablename__ = "blockchain_records"

    id = Column(Integer, primary_key=True, index=True)
    donation_id = Column(Integer, ForeignKey("donations.id"), nullable=False, unique=True)
    transaction_hash = Column(String(100), unique=True, nullable=False)
    block_number = Column(Integer, nullable=True)
    network = Column(String(50), default="hardhat-local")
    donor_hash = Column(String(100), nullable=False)
    ngo_hash = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
