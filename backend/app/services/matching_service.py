"""
AI Smart Matching Service.

Match Score = 40% Location + 30% Urgency + 20% Resource Match + 10% Availability
"""

import math
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.ngo import NGO, NGOStatus
from app.models.request import Request, UrgencyLevel
from app.models.donation import Donation


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return distance in kilometers between two GPS coordinates."""
    R = 6371  # Earth radius in km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def location_score(distance_km: float, max_distance: float = 50.0) -> float:
    """Score 1.0 (closest) → 0.0 (max_distance or beyond)."""
    if distance_km >= max_distance:
        return 0.0
    return max(0.0, 1.0 - (distance_km / max_distance))


def urgency_score(urgency: UrgencyLevel) -> float:
    return {
        UrgencyLevel.CRITICAL: 1.0,
        UrgencyLevel.HIGH: 0.75,
        UrgencyLevel.MEDIUM: 0.5,
        UrgencyLevel.LOW: 0.25,
    }.get(urgency, 0.5)


def resource_match_score(needed: str, offered: str) -> float:
    return 1.0 if needed.lower() == offered.lower() else 0.0


def availability_score(ngo: NGO, db: Session) -> float:
    """Score based on NGO activity: fewer recent pending donations = more available."""
    recent_pending = db.query(Donation).filter(
        Donation.ngo_id == ngo.id,
        Donation.status.in_(["pending", "accepted", "pickup_scheduled"]),
    ).count()
    if recent_pending == 0:
        return 1.0
    elif recent_pending < 5:
        return 0.75
    elif recent_pending < 10:
        return 0.5
    else:
        return 0.25


def compute_match_score(
    distance_km: float,
    urgency: UrgencyLevel,
    resource_offered: str,
    resource_needed: str,
    avail_score: float,
) -> float:
    loc = location_score(distance_km)
    urg = urgency_score(urgency)
    res = resource_match_score(resource_needed, resource_offered)
    return round(loc * 0.4 + urg * 0.3 + res * 0.2 + avail_score * 0.1, 4)


def get_best_ngo_match(
    db: Session,
    resource_type: str,
    lat: float,
    lng: float,
    is_emergency: bool = False,
) -> Optional[dict]:
    """Return the best matching NGO for a donation."""
    approved_ngos = db.query(NGO).filter(
        NGO.verification_status == NGOStatus.APPROVED,
        NGO.is_active == True,
    ).all()

    best: Optional[dict] = None
    best_score = -1.0

    for ngo in approved_ngos:
        # Find active request matching resource
        request = db.query(Request).filter(
            Request.ngo_id == ngo.id,
            Request.resource_needed == resource_type,
            Request.is_fulfilled == False,
        ).order_by(Request.urgency.desc()).first()

        if not request and not is_emergency:
            continue

        urgency = request.urgency if request else UrgencyLevel.MEDIUM
        # Emergency overrides to CRITICAL
        if is_emergency:
            urgency = UrgencyLevel.CRITICAL

        dist = haversine_distance(lat, lng, ngo.latitude, ngo.longitude)
        avail = availability_score(ngo, db)
        score = compute_match_score(dist, urgency, resource_type, resource_type, avail)

        if score > best_score:
            best_score = score
            best = {
                "ngo_id": ngo.id,
                "ngo_name": ngo.name,
                "score": score,
                "distance_km": round(dist, 2),
                "urgency": urgency.value,
            }

    return best


def get_top_matches(
    db: Session,
    resource_type: str,
    lat: float,
    lng: float,
    is_emergency: bool = False,
    limit: int = 5,
) -> List[dict]:
    """Return top-N matching NGOs for a donation."""
    approved_ngos = db.query(NGO).filter(
        NGO.verification_status == NGOStatus.APPROVED,
        NGO.is_active == True,
    ).all()

    results = []
    for ngo in approved_ngos:
        request = db.query(Request).filter(
            Request.ngo_id == ngo.id,
            Request.resource_needed == resource_type,
            Request.is_fulfilled == False,
        ).first()

        urgency = request.urgency if request else UrgencyLevel.LOW
        if is_emergency:
            urgency = UrgencyLevel.CRITICAL

        dist = haversine_distance(lat, lng, ngo.latitude, ngo.longitude)
        avail = availability_score(ngo, db)
        score = compute_match_score(dist, urgency, resource_type, resource_type, avail)

        results.append({
            "ngo_id": ngo.id,
            "ngo_name": ngo.name,
            "score": score,
            "distance_km": round(dist, 2),
            "urgency": urgency.value,
            "city": ngo.city,
            "logo_url": ngo.logo_url,
        })

    return sorted(results, key=lambda x: x["score"], reverse=True)[:limit]
