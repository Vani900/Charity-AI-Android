"""
Analytics API router.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta

from app.database import get_db
from app.models.user import User
from app.models.donation import Donation
from app.models.ngo import NGO, NGOStatus
from app.utils.dependencies import get_current_user

router = APIRouter()


@router.get("/summary", summary="User impact dashboard summary")
def user_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donations = db.query(Donation).filter(Donation.user_id == current_user.id).all()
    by_resource = {}
    for d in donations:
        by_resource[d.resource_type.value] = by_resource.get(d.resource_type.value, 0) + 1

    verified_count = sum(1 for d in donations if d.status.value == "verified")
    people_helped = verified_count * 3  # Estimate 3 people per verified donation

    return {
        "total_donations": len(donations),
        "verified_donations": verified_count,
        "people_helped": people_helped,
        "donations_by_resource": by_resource,
        "message": f"Your donations helped {people_helped} people! 🌟",
    }


@router.get("/monthly-trend", summary="Monthly donation trend for last 6 months")
def monthly_trend(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    months = []
    for i in range(5, -1, -1):
        target = datetime.utcnow() - timedelta(days=30 * i)
        count = db.query(Donation).filter(
            Donation.user_id == current_user.id,
            extract("month", Donation.created_at) == target.month,
            extract("year", Donation.created_at) == target.year,
        ).count()
        months.append({
            "month": target.strftime("%b %Y"),
            "donations": count,
        })
    return {"trend": months}


@router.get("/platform", summary="Platform-wide public stats")
def platform_stats(db: Session = Depends(get_db)):
    total_donations = db.query(Donation).count()
    total_ngos = db.query(NGO).filter(NGO.verification_status == NGOStatus.APPROVED).count()
    total_users = db.query(User).count()
    total_verified = db.query(Donation).filter(Donation.status == "verified").count()

    return {
        "total_donations": total_donations,
        "total_ngos": total_ngos,
        "total_users": total_users,
        "total_verified": total_verified,
        "people_helped_estimate": total_verified * 3,
    }
