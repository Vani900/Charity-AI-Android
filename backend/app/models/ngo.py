"""
NGO SQLAlchemy model.
"""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Enum, Text
from app.database import Base


class NGOStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class NGO(Base):
    __tablename__ = "ngos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)  # FK to users
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    registration_number = Column(String(100), unique=True, nullable=True)
    verification_status = Column(Enum(NGOStatus), default=NGOStatus.PENDING)

    # Contact
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(20), nullable=True)
    website = Column(String(500), nullable=True)

    # Location
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)

    # Media
    logo_url = Column(String(500), nullable=True)
    banner_url = Column(String(500), nullable=True)
    documents = Column(Text, nullable=True)  # JSON list of doc URLs

    # Stats (denormalized for performance)
    total_donations_received = Column(Integer, default=0)
    total_people_helped = Column(Integer, default=0)

    is_active = Column(Boolean, default=True)
    rejection_reason = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)
