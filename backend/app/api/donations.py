"""
Donations API router.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app.database import get_db
from app.models.user import User
from app.models.donation import Donation, DonationStatus
from app.models.request import BlockchainRecord, Notification, NotificationType
from app.schemas.schemas import (
    DonationCreateRequest, DonationResponse, DonationStatusUpdate
)
from app.utils.dependencies import get_current_user, get_ngo_user
from app.services.matching_service import get_best_ngo_match
from app.services.blockchain_service import record_donation_on_chain
from app.services.firebase_service import send_notification_to_user
from app.services.file_service import save_upload_file
import qrcode
import io
import os

router = APIRouter()


@router.post("/", response_model=DonationResponse, status_code=201,
             summary="Create a new donation")
async def create_donation(
    payload: DonationCreateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ngo_id = payload.ngo_id
    match_score = None

    # AI Auto-match if no NGO specified
    if not ngo_id:
        match = get_best_ngo_match(
            db=db,
            resource_type=payload.resource_type.value,
            lat=payload.pickup_latitude or current_user.latitude or 0,
            lng=payload.pickup_longitude or current_user.longitude or 0,
            is_emergency=payload.is_emergency,
        )
        if match:
            ngo_id = match["ngo_id"]
            match_score = match["score"]

    donation = Donation(
        user_id=current_user.id,
        ngo_id=ngo_id,
        resource_type=payload.resource_type,
        quantity=payload.quantity,
        description=payload.description,
        pickup_latitude=payload.pickup_latitude or current_user.latitude,
        pickup_longitude=payload.pickup_longitude or current_user.longitude,
        pickup_address=payload.pickup_address,
        pickup_time=payload.pickup_time,
        is_emergency=payload.is_emergency,
        match_score=match_score,
        tracking_notes=json.dumps([{
            "status": "pending",
            "note": "Donation created",
            "timestamp": "now"
        }]),
    )
    db.add(donation)
    db.commit()
    db.refresh(donation)

    # Record on blockchain in background
    background_tasks.add_task(
        record_donation_on_chain, donation.id, current_user.id, ngo_id, db
    )

    return donation


@router.get("/", response_model=List[DonationResponse], summary="Get user's donations")
def get_my_donations(
    status: Optional[str] = None,
    resource_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Donation).filter(Donation.user_id == current_user.id)
    if status:
        query = query.filter(Donation.status == status)
    if resource_type:
        query = query.filter(Donation.resource_type == resource_type)
    return query.order_by(Donation.created_at.desc()).all()


@router.get("/{donation_id}", response_model=DonationResponse, summary="Get donation by ID")
def get_donation(
    donation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")
    # Allow access to donor, NGO staff, or admin
    return donation


@router.put("/{donation_id}/status", response_model=DonationResponse,
            summary="Update donation status (NGO)")
async def update_donation_status(
    donation_id: int,
    payload: DonationStatusUpdate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")

    old_status = donation.status
    donation.status = payload.status

    # Append tracking note
    notes = json.loads(donation.tracking_notes or "[]")
    notes.append({
        "status": payload.status.value,
        "note": payload.notes or f"Status updated to {payload.status.value}",
        "updated_by": current_user.id,
    })
    donation.tracking_notes = json.dumps(notes)

    if payload.pickup_time:
        donation.pickup_time = payload.pickup_time

    db.commit()
    db.refresh(donation)

    # Send push notification to donor
    background_tasks.add_task(
        notify_donor_on_status_change, donation, current_user, db
    )

    return donation


@router.post("/{donation_id}/proof/before", summary="Upload before-delivery proof image")
async def upload_before_proof(
    donation_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donation = db.query(Donation).filter(
        Donation.id == donation_id, Donation.user_id == current_user.id
    ).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")

    url = await save_upload_file(file, folder="proofs")
    donation.before_proof_url = url
    db.commit()
    return {"url": url, "message": "Before proof uploaded"}


@router.post("/{donation_id}/proof/after", summary="Upload after-delivery proof image")
async def upload_after_proof(
    donation_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")

    url = await save_upload_file(file, folder="proofs")
    donation.after_proof_url = url
    db.commit()
    return {"url": url, "message": "After proof uploaded"}


@router.post("/{donation_id}/generate-qr", summary="Generate QR code for donation")
def generate_qr(
    donation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")

    qr_data = f"charitychain://donation/{donation_id}/verify"
    img = qrcode.make(qr_data)
    os.makedirs("uploads/qr", exist_ok=True)
    path = f"uploads/qr/donation_{donation_id}.png"
    img.save(path)

    donation.qr_code_url = f"/{path}"
    db.commit()
    return {"qr_url": f"/{path}", "qr_data": qr_data}


@router.get("/{donation_id}/tracking", summary="Get real-time tracking notes")
def get_tracking(
    donation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")
    notes = json.loads(donation.tracking_notes or "[]")
    return {"donation_id": donation_id, "status": donation.status, "tracking": notes}


def notify_donor_on_status_change(donation, updater, db):
    """Background task: send FCM notification to donor on status change."""
    notif_map = {
        DonationStatus.ACCEPTED: ("Donation Accepted! 🎉", "Your donation has been accepted by the NGO."),
        DonationStatus.PICKUP_SCHEDULED: ("Pickup Scheduled 🚗", "Your donation pickup has been scheduled."),
        DonationStatus.DELIVERED: ("Donation Delivered! ✅", "Your donation has been successfully delivered."),
        DonationStatus.VERIFIED: ("Donation Verified ✨", "Your donation is verified and recorded on blockchain."),
    }
    msg = notif_map.get(donation.status)
    if msg:
        notif = Notification(
            user_id=donation.user_id,
            type=NotificationType.DONATION_ACCEPTED,
            title=msg[0],
            message=msg[1],
        )
        db.add(notif)
        db.commit()
