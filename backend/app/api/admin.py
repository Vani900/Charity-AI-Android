"""
Admin API router – NGO approval, user management, fraud detection, reports.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models.user import User, UserRole
from app.models.ngo import NGO, NGOStatus
from app.models.donation import Donation, DonationStatus
from app.models.request import Notification, NotificationType
from app.schemas.schemas import NGOVerifyRequest, UserResponse
from app.utils.dependencies import get_admin_user
from app.services.firebase_service import send_notification_to_user

router = APIRouter()


@router.get("/dashboard", summary="Admin overview dashboard stats")
def admin_dashboard(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    total_users = db.query(User).filter(User.role == UserRole.USER).count()
    total_ngos = db.query(NGO).count()
    pending_ngos = db.query(NGO).filter(NGO.verification_status == NGOStatus.PENDING).count()
    total_donations = db.query(Donation).count()
    today = datetime.utcnow().date()
    today_donations = db.query(Donation).filter(
        func.date(Donation.created_at) == today
    ).count()

    return {
        "total_users": total_users,
        "total_ngos": total_ngos,
        "pending_ngos": pending_ngos,
        "total_donations": total_donations,
        "today_donations": today_donations,
    }


# ─── NGO Verification ─────────────────────────────────────────────────────────

@router.get("/ngos/pending", summary="List NGOs pending verification")
def list_pending_ngos(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    return db.query(NGO).filter(NGO.verification_status == NGOStatus.PENDING).all()


@router.put("/ngos/{ngo_id}/verify", summary="Approve or reject an NGO")
def verify_ngo(
    ngo_id: int,
    payload: NGOVerifyRequest,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO not found")

    ngo.verification_status = payload.status
    ngo.rejection_reason = payload.rejection_reason
    if payload.status == NGOStatus.APPROVED:
        ngo.approved_at = datetime.utcnow()

    db.commit()

    # Notify NGO owner
    notif_type = NotificationType.NGO_VERIFIED if payload.status == NGOStatus.APPROVED else NotificationType.NGO_REJECTED
    msg = "Your NGO has been approved! 🎉" if payload.status == NGOStatus.APPROVED else f"NGO rejected: {payload.rejection_reason}"
    notif = Notification(
        user_id=ngo.user_id,
        type=notif_type,
        title="NGO Verification Update",
        message=msg,
    )
    db.add(notif)
    db.commit()

    return {"message": f"NGO {payload.status.value}", "ngo_id": ngo_id}


# ─── User Management ──────────────────────────────────────────────────────────

@router.get("/users", response_model=List[UserResponse], summary="List all users")
def list_users(
    role: Optional[str] = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    return query.order_by(User.created_at.desc()).all()


@router.put("/users/{user_id}/toggle", summary="Activate/deactivate user account")
def toggle_user(
    user_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = not user.is_active
    db.commit()
    return {"user_id": user_id, "is_active": user.is_active}


# ─── Donation Monitoring ──────────────────────────────────────────────────────

@router.get("/donations", summary="All donations with filters")
def list_all_donations(
    status: Optional[str] = None,
    resource_type: Optional[str] = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    query = db.query(Donation)
    if status:
        query = query.filter(Donation.status == status)
    if resource_type:
        query = query.filter(Donation.resource_type == resource_type)
    return query.order_by(Donation.created_at.desc()).limit(200).all()


# ─── Fraud Detection ──────────────────────────────────────────────────────────

@router.get("/fraud-detection", summary="Detect suspicious activity")
def fraud_detection(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """
    Simple heuristics:
    - Users with >10 donations in 24h
    - Donations without proof after 7 days of DELIVERED status
    """
    cutoff_24h = datetime.utcnow() - timedelta(hours=24)
    cutoff_7d = datetime.utcnow() - timedelta(days=7)

    # High-volume donors
    suspicious_donors = (
        db.query(Donation.user_id, func.count(Donation.id).label("count"))
        .filter(Donation.created_at >= cutoff_24h)
        .group_by(Donation.user_id)
        .having(func.count(Donation.id) > 10)
        .all()
    )

    # Delivered without proof
    unproven_deliveries = db.query(Donation).filter(
        Donation.status == DonationStatus.DELIVERED,
        Donation.after_proof_url == None,
        Donation.updated_at <= cutoff_7d,
    ).count()

    return {
        "suspicious_high_volume_donors": [
            {"user_id": r[0], "donation_count": r[1]} for r in suspicious_donors
        ],
        "delivered_without_proof": unproven_deliveries,
    }


# ─── Analytics ────────────────────────────────────────────────────────────────

@router.get("/analytics", summary="Platform-wide analytics")
def platform_analytics(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    by_resource = {}
    for d in db.query(Donation).all():
        key = d.resource_type.value
        by_resource[key] = by_resource.get(key, 0) + 1

    by_status = {}
    for d in db.query(Donation).all():
        key = d.status.value
        by_status[key] = by_status.get(key, 0) + 1

    return {
        "total_donations": db.query(Donation).count(),
        "total_users": db.query(User).count(),
        "total_ngos": db.query(NGO).filter(NGO.verification_status == NGOStatus.APPROVED).count(),
        "donations_by_resource": by_resource,
        "donations_by_status": by_status,
    }
