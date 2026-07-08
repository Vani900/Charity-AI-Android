"""
Pydantic schemas for all API endpoints.
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.user import UserRole
from app.models.donation import ResourceType, DonationStatus
from app.models.ngo import NGOStatus
from app.models.request import UrgencyLevel, NotificationType


# ─── Auth Schemas ─────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    phone: str = Field(..., min_length=10, max_length=20)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)
    role: UserRole = UserRole.USER

class OTPRequest(BaseModel):
    phone: str

class OTPVerifyRequest(BaseModel):
    phone: str
    otp: str

class LoginRequest(BaseModel):
    phone: str
    password: str

class GoogleLoginRequest(BaseModel):
    google_id: str
    name: str
    email: str
    avatar_url: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict

class RefreshRequest(BaseModel):
    refresh_token: str


# ─── User Schemas ──────────────────────────────────────────────────────────────

class UserResponse(BaseModel):
    id: int
    name: str
    email: Optional[str]
    phone: str
    role: UserRole
    latitude: Optional[float]
    longitude: Optional[float]
    address: Optional[str]
    avatar_url: Optional[str]
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    bio: Optional[str] = None
    fcm_token: Optional[str] = None


# ─── NGO Schemas ──────────────────────────────────────────────────────────────

class NGOCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    registration_number: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    website: Optional[str] = None
    latitude: float
    longitude: float
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None

class NGOResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    verification_status: NGOStatus
    latitude: float
    longitude: float
    address: Optional[str]
    city: Optional[str]
    logo_url: Optional[str]
    total_donations_received: int
    total_people_helped: int
    created_at: datetime

    class Config:
        from_attributes = True

class NGOVerifyRequest(BaseModel):
    status: NGOStatus
    rejection_reason: Optional[str] = None


# ─── Donation Schemas ─────────────────────────────────────────────────────────

class DonationCreateRequest(BaseModel):
    ngo_id: Optional[int] = None
    resource_type: ResourceType
    quantity: str
    description: Optional[str] = None
    pickup_latitude: Optional[float] = None
    pickup_longitude: Optional[float] = None
    pickup_address: Optional[str] = None
    pickup_time: Optional[datetime] = None
    is_emergency: bool = False

class DonationResponse(BaseModel):
    id: int
    user_id: int
    ngo_id: Optional[int]
    resource_type: ResourceType
    quantity: str
    status: DonationStatus
    is_emergency: bool
    before_proof_url: Optional[str]
    after_proof_url: Optional[str]
    transaction_hash: Optional[str]
    match_score: Optional[float]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DonationStatusUpdate(BaseModel):
    status: DonationStatus
    notes: Optional[str] = None
    pickup_time: Optional[datetime] = None


# ─── Request Schemas ──────────────────────────────────────────────────────────

class RequestCreateRequest(BaseModel):
    resource_needed: ResourceType
    urgency: UrgencyLevel = UrgencyLevel.MEDIUM
    quantity: str
    description: Optional[str] = None
    is_emergency: bool = False
    expires_at: Optional[datetime] = None

class RequestResponse(BaseModel):
    id: int
    ngo_id: int
    resource_needed: str
    urgency: UrgencyLevel
    quantity: str
    is_emergency: bool
    is_fulfilled: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Notification Schemas ─────────────────────────────────────────────────────

class NotificationResponse(BaseModel):
    id: int
    type: NotificationType
    title: str
    message: str
    is_read: bool
    read_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Matching Schema ──────────────────────────────────────────────────────────

class MatchRequest(BaseModel):
    resource_type: ResourceType
    latitude: float
    longitude: float
    is_emergency: bool = False

class MatchResult(BaseModel):
    ngo: NGOResponse
    match_score: float
    distance_km: float
    urgency_score: float
    resource_match: float
    availability_score: float


# ─── Blockchain Schema ────────────────────────────────────────────────────────

class BlockchainRecordResponse(BaseModel):
    id: int
    donation_id: int
    transaction_hash: str
    block_number: Optional[int]
    network: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Analytics Schema ─────────────────────────────────────────────────────────

class AnalyticsSummary(BaseModel):
    total_donations: int
    total_users: int
    total_ngos: int
    total_people_helped: int
    donations_by_resource: dict
    monthly_trend: List[dict]
    top_ngos: List[dict]
