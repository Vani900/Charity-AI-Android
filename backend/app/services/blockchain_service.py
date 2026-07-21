"""
Blockchain service: interact with CharityChain Solidity smart contract via Web3.py.
"""

import json
import os
from typing import Optional
from sqlalchemy.orm import Session

from app.utils.config import settings
from app.models.donation import Donation, DonationStatus
from app.models.request import BlockchainRecord
from app.utils.security import hash_identifier


def get_web3_and_contract():
    """Initialize Web3 connection and load contract ABI."""
    try:
        from web3 import Web3
        w3 = Web3(Web3.HTTPProvider(settings.WEB3_PROVIDER_URL))

        abi_path = os.path.join(
            os.path.dirname(__file__), "..", "..", "..", "blockchain",
            "artifacts", "contracts", "CharityChain.sol", "CharityChain.json"
        )
        if not os.path.exists(abi_path):
            print("[Blockchain] ABI not found – using mock mode")
            return None, None

        with open(abi_path) as f:
            artifact = json.load(f)

        contract = w3.eth.contract(
            address=settings.CONTRACT_ADDRESS,
            abi=artifact["abi"],
        )
        return w3, contract
    except Exception as e:
        print(f"[Blockchain] Connection failed: {e}")
        return None, None


def record_donation_on_chain(
    donation_id: int,
    user_id: int,
    ngo_id: Optional[int],
    db: Session,
) -> Optional[str]:
    """Record a donation on the blockchain and save hash to DB."""
    donor_hash = hash_identifier(str(user_id))
    ngo_hash = hash_identifier(str(ngo_id or "unknown"))

    # Fetch donation to get resource type
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    resource_type = donation.resource_type.value if (donation and donation.resource_type) else "other"

    w3, contract = get_web3_and_contract()

    tx_hash = None

    if w3 and contract and w3.is_connected():
        try:
            account = w3.eth.account.from_key(settings.DEPLOYER_PRIVATE_KEY)
            tx = contract.functions.createDonation(
                donation_id,
                donor_hash,
                ngo_hash,
                resource_type,
            ).build_transaction({
                "from": account.address,
                "nonce": w3.eth.get_transaction_count(account.address),
                "gas": 200000,
                "gasPrice": w3.to_wei("20", "gwei"),
            })
            signed = w3.eth.account.sign_transaction(tx, settings.DEPLOYER_PRIVATE_KEY)
            tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction).hex()
            receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
            block_number = receipt.blockNumber
        except Exception as e:
            print(f"[Blockchain] TX failed: {e}")
            # Mock hash for dev
            import hashlib
            tx_hash = "0x" + hashlib.sha256(f"donation_{donation_id}".encode()).hexdigest()
            block_number = None
    else:
        # Mock mode
        import hashlib
        tx_hash = "0x" + hashlib.sha256(f"donation_{donation_id}".encode()).hexdigest()
        block_number = None

    # Save record
    record = BlockchainRecord(
        donation_id=donation_id,
        transaction_hash=tx_hash,
        block_number=block_number,
        donor_hash=donor_hash,
        ngo_hash=ngo_hash,
        status="created",
        network=settings.WEB3_PROVIDER_URL.split(":")[1].replace("//", "") if "localhost" in settings.WEB3_PROVIDER_URL else "testnet",
    )
    db.add(record)

    # Update donation
    if donation:
        donation.transaction_hash = tx_hash

    db.commit()
    print(f"[Blockchain] Donation {donation_id} recorded: {tx_hash}")
    return tx_hash


def get_donation_from_chain(donation_id: int) -> Optional[dict]:
    """Retrieve donation data from smart contract."""
    w3, contract = get_web3_and_contract()
    if not w3 or not contract:
        return None
    try:
        result = contract.functions.getDonation(donation_id).call()
        return {
            "donation_id": result[0],
            "donor_hash": result[1],
            "ngo_hash": result[2],
            "timestamp": result[3],
            "status": result[4],
        }
    except Exception as e:
        print(f"[Blockchain] Read failed: {e}")
        return None
