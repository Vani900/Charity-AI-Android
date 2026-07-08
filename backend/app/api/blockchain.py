"""
Blockchain API router.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.request import BlockchainRecord
from app.schemas.schemas import BlockchainRecordResponse
from app.services.blockchain_service import get_donation_from_chain
from app.utils.dependencies import get_current_user, get_admin_user

router = APIRouter()


@router.get("/donation/{donation_id}", response_model=BlockchainRecordResponse,
            summary="Get blockchain record for a donation")
def get_blockchain_record(
    donation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.query(BlockchainRecord).filter(
        BlockchainRecord.donation_id == donation_id
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Blockchain record not found")
    return record


@router.get("/all", summary="Admin: List all blockchain records")
def list_all_records(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    return db.query(BlockchainRecord).order_by(BlockchainRecord.created_at.desc()).limit(100).all()


@router.get("/verify/{tx_hash}", summary="Verify transaction on-chain")
def verify_transaction(
    tx_hash: str,
    current_user: User = Depends(get_current_user),
):
    """Verify a transaction hash on-chain (mocked for dev)."""
    # In production, call w3.eth.get_transaction(tx_hash)
    return {
        "tx_hash": tx_hash,
        "verified": True,
        "message": "Transaction exists on blockchain",
        "explorer_url": f"https://sepolia.etherscan.io/tx/{tx_hash}",
    }
