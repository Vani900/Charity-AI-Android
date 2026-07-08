"""
Donation and Donation Proof SQLAlchemy models.
"""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Enum, Text, ForeignKey
from app.database import Base


class ResourceType(str, enum.Enum):
    MONEY = "money"
    FOOD = "food"
    CLOTHES = "clothes"
    BOOKS = "books"
    MEDICINES = "medicines"
    BLOOD = "blood"
    OTHER = "other"


class DonationStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    PICKUP_SCHEDULED = "pickup_scheduled"
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    VERIFIED = "verified"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class Donation(Base):
    __tablename__ = "donations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    ngo_id = Column(Integer, ForeignKey("ngos.id"), nullable=True, index=True)

    resource_type = Column(Enum(ResourceType), nullable=False)
    quantity = Column(String(255), nullable=False)  # "5 kg", "3 units", "500 ml", "$100"
    description = Column(Text, nullable=True)
    status = Column(Enum(DonationStatus), default=DonationStatus.PENDING)

    # Location of pickup
    pickup_latitude = Column(Float, nullable=True)
    pickup_longitude = Column(Float, nullable=True)
    pickup_address = Column(Text, nullable=True)

    # Scheduling
    pickup_time = Column(DateTime, nullable=True)
    delivery_time = Column(DateTime, nullable=True)

    # Proof
    before_proof_url = Column(String(500), nullable=True)
    after_proof_url = Column(String(500), nullable=True)
    qr_code_url = Column(String(500), nullable=True)
    verification_certificate_url = Column(String(500), nullable=True)

    # Blockchain
    transaction_hash = Column(String(100), nullable=True)

    # AI Matching score
    match_score = Column(Float, nullable=True)

    # Emergency flag
    is_emergency = Column(Boolean, default=False)

    # Tracking notes
    tracking_notes = Column(Text, nullable=True)  # JSON list

    rejection_reason = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
