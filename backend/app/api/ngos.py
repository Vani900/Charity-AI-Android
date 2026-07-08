"""
NGO API router.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.models.ngo import NGO, NGOStatus
from app.models.donation import Donation
from app.models.request import Request
from app.schemas.schemas import (
    NGOCreateRequest, NGOResponse, RequestCreateRequest, RequestResponse
)
from app.utils.dependencies import get_current_user, get_ngo_user
from app.services.file_service import save_upload_file

router = APIRouter()


@router.post("/register", response_model=NGOResponse, status_code=201,
             summary="Register a new NGO")
def register_ngo(
    payload: NGOCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(NGO).filter(NGO.user_id == current_user.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="NGO already registered for this user")

    ngo = NGO(
        user_id=current_user.id,
        name=payload.name,
        description=payload.description,
        registration_number=payload.registration_number,
        contact_email=payload.contact_email,
        contact_phone=payload.contact_phone,
        website=payload.website,
        latitude=payload.latitude,
        longitude=payload.longitude,
        address=payload.address,
        city=payload.city,
        state=payload.state,
    )
    db.add(ngo)

    # Update user role to NGO
    current_user.role = UserRole.NGO
    db.commit()
    db.refresh(ngo)
    return ngo


@router.get("/", response_model=List[NGOResponse], summary="List all approved NGOs")
def list_ngos(
    city: Optional[str] = None,
    resource: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(NGO).filter(NGO.verification_status == NGOStatus.APPROVED, NGO.is_active == True)
    if city:
        query = query.filter(NGO.city.ilike(f"%{city}%"))
    return query.all()


@router.get("/my", response_model=NGOResponse, summary="Get current user's NGO profile")
def get_my_ngo(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ngo = db.query(NGO).filter(NGO.user_id == current_user.id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO not found")
    return ngo


@router.get("/{ngo_id}", response_model=NGOResponse, summary="Get NGO by ID")
def get_ngo(ngo_id: int, db: Session = Depends(get_db)):
    ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO not found")
    return ngo


@router.post("/my/logo", summary="Upload NGO logo")
async def upload_logo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ngo = db.query(NGO).filter(NGO.user_id == current_user.id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO not found")
    url = await save_upload_file(file, folder="logos")
    ngo.logo_url = url
    db.commit()
    return {"logo_url": url}


# ─── Requirement Posts ────────────────────────────────────────────────────────

@router.post("/my/requests", response_model=RequestResponse, status_code=201,
             summary="Create a resource requirement post")
def create_request(
    payload: RequestCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ngo = db.query(NGO).filter(NGO.user_id == current_user.id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO profile not found")
    if ngo.verification_status != NGOStatus.APPROVED:
        raise HTTPException(status_code=403, detail="NGO not yet approved")

    req = Request(
        ngo_id=ngo.id,
        resource_needed=payload.resource_needed.value,
        urgency=payload.urgency,
        quantity=payload.quantity,
        description=payload.description,
        is_emergency=payload.is_emergency,
        expires_at=payload.expires_at,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.get("/my/requests", response_model=List[RequestResponse],
            summary="Get all requests for current NGO")
def get_ngo_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ngo = db.query(NGO).filter(NGO.user_id == current_user.id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO not found")
    return db.query(Request).filter(Request.ngo_id == ngo.id).all()


@router.get("/my/donations", summary="Get donations for current NGO")
def get_ngo_donations(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ngo = db.query(NGO).filter(NGO.user_id == current_user.id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO not found")

    query = db.query(Donation).filter(Donation.ngo_id == ngo.id)
    if status:
        query = query.filter(Donation.status == status)
    return query.order_by(Donation.created_at.desc()).all()


@router.get("/my/analytics", summary="NGO analytics summary")
def ngo_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ngo = db.query(NGO).filter(NGO.user_id == current_user.id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO not found")

    donations = db.query(Donation).filter(Donation.ngo_id == ngo.id).all()
    by_resource = {}
    by_status = {}
    for d in donations:
        by_resource[d.resource_type.value] = by_resource.get(d.resource_type.value, 0) + 1
        by_status[d.status.value] = by_status.get(d.status.value, 0) + 1

    return {
        "ngo_id": ngo.id,
        "total_donations": len(donations),
        "people_helped": ngo.total_people_helped,
        "donations_by_resource": by_resource,
        "donations_by_status": by_status,
    }
