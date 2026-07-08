"""
Models package – import all models here so Alembic can detect them.
"""

from app.models.user import User, UserRole
from app.models.ngo import NGO, NGOStatus
from app.models.donation import Donation, DonationStatus, ResourceType
from app.models.request import Request, Notification, BlockchainRecord, UrgencyLevel, NotificationType

__all__ = [
    "User", "UserRole",
    "NGO", "NGOStatus",
    "Donation", "DonationStatus", "ResourceType",
    "Request", "Notification", "BlockchainRecord",
    "UrgencyLevel", "NotificationType",
]
