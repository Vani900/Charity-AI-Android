"""
Security utilities: password hashing, OTP generation.
"""

from passlib.context import CryptContext
import pyotp
import hashlib
from app.utils.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def generate_otp(phone: str) -> str:
    """Generate a time-based OTP bound to phone number."""
    key = hashlib.sha256(f"{settings.OTP_SECRET}{phone}".encode()).hexdigest()[:32]
    totp = pyotp.TOTP(pyotp.random_base32(), interval=settings.OTP_EXPIRE_MINUTES * 60)
    # For demo: use HOTP with phone-derived key
    hotp = pyotp.HOTP(key)
    import time
    counter = int(time.time()) // (settings.OTP_EXPIRE_MINUTES * 60)
    return hotp.at(counter)


def verify_otp(phone: str, otp: str) -> bool:
    """Verify OTP is valid within the time window."""
    key = hashlib.sha256(f"{settings.OTP_SECRET}{phone}".encode()).hexdigest()[:32]
    hotp = pyotp.HOTP(key)
    import time
    counter = int(time.time()) // (settings.OTP_EXPIRE_MINUTES * 60)
    # Check current and previous window
    return hotp.at(counter) == otp or hotp.at(counter - 1) == otp


def hash_identifier(value: str) -> str:
    """Create SHA-256 hash for blockchain anonymization."""
    return "0x" + hashlib.sha256(value.encode()).hexdigest()
