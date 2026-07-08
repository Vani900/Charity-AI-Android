"""
AI Matching API router.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.schemas import MatchRequest
from app.services.matching_service import get_top_matches, get_best_ngo_match
from app.utils.dependencies import get_current_user

router = APIRouter()


@router.post("/", summary="Get top NGO matches for a donation")
def get_matches(
    payload: MatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    matches = get_top_matches(
        db=db,
        resource_type=payload.resource_type.value,
        lat=payload.latitude,
        lng=payload.longitude,
        is_emergency=payload.is_emergency,
    )
    return {"matches": matches, "total": len(matches)}


@router.post("/best", summary="Get single best NGO match")
def get_best_match(
    payload: MatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    match = get_best_ngo_match(
        db=db,
        resource_type=payload.resource_type.value,
        lat=payload.latitude,
        lng=payload.longitude,
        is_emergency=payload.is_emergency,
    )
    if not match:
        return {"match": None, "message": "No matching NGOs found"}
    return {"match": match}
