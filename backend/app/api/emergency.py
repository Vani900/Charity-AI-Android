"""
Emergency Mode API router.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.ngo import NGO, NGOStatus
from app.models.request import Request, UrgencyLevel
from app.services.matching_service import haversine_distance
from app.utils.dependencies import get_current_user

router = APIRouter()

EMERGENCY_TYPES = [
    {"type": "blood", "label": "Blood Needed 🩸", "icon": "🩸"},
    {"type": "food", "label": "Food Crisis 🍚", "icon": "🍚"},
    {"type": "medicines", "label": "Medical Emergency 💊", "icon": "💊"},
    {"type": "clothes", "label": "Flood Relief 🌊", "icon": "🌊"},
]


@router.get("/alerts", summary="Get active emergency alerts near user")
def get_emergency_alerts(
    lat: float,
    lng: float,
    radius_km: float = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return critical/emergency requests within radius."""
    emergency_requests = db.query(Request).filter(
        Request.is_emergency == True,
        Request.is_fulfilled == False,
        Request.urgency.in_([UrgencyLevel.CRITICAL, UrgencyLevel.HIGH]),
    ).all()

    nearby = []
    for req in emergency_requests:
        ngo = db.query(NGO).filter(NGO.id == req.ngo_id).first()
        if not ngo:
            continue
        dist = haversine_distance(lat, lng, ngo.latitude, ngo.longitude)
        if dist <= radius_km:
            nearby.append({
                "request_id": req.id,
                "ngo_id": ngo.id,
                "ngo_name": ngo.name,
                "ngo_address": ngo.address,
                "resource_needed": req.resource_needed,
                "urgency": req.urgency.value,
                "quantity": req.quantity,
                "distance_km": round(dist, 2),
                "is_emergency": True,
            })

    return {
        "alerts": sorted(nearby, key=lambda x: x["distance_km"]),
        "total": len(nearby),
        "emergency_types": EMERGENCY_TYPES,
    }


@router.get("/types", summary="Get list of emergency donation types")
def get_emergency_types():
    return {"types": EMERGENCY_TYPES}


@router.post("/one-tap-donate", summary="One-tap emergency donation")
def one_tap_donate(
    ngo_id: int,
    resource_type: str,
    lat: float,
    lng: float,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Quick donate action for emergency mode – creates a pending donation immediately."""
    from app.models.donation import Donation, ResourceType
    donation = Donation(
        user_id=current_user.id,
        ngo_id=ngo_id,
        resource_type=resource_type,
        quantity="To be confirmed",
        pickup_latitude=lat,
        pickup_longitude=lng,
        is_emergency=True,
        tracking_notes='[{"status": "pending", "note": "Emergency one-tap donation created"}]',
    )
    db.add(donation)
    db.commit()
    db.refresh(donation)
    return {
        "message": "Emergency donation created! 🚨 NGO will contact you shortly.",
        "donation_id": donation.id,
    }
