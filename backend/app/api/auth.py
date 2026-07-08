"""
Authentication API router: OTP login, Google sign-in, registration, token refresh.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.schemas import (
    RegisterRequest, OTPRequest, OTPVerifyRequest, LoginRequest,
    GoogleLoginRequest, TokenResponse, RefreshRequest, UserResponse, UpdateProfileRequest
)
from app.utils.security import hash_password, verify_password, generate_otp, verify_otp
from app.utils.jwt import create_access_token, create_refresh_token, verify_token
from app.utils.dependencies import get_current_user
from app.services.firebase_service import send_push_notification

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201,
             summary="Register a new user")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    # Check existing phone
    existing = db.query(User).filter(User.phone == payload.phone).first()
    if existing:
        raise HTTPException(status_code=400, detail="Phone number already registered")

    if payload.email:
        existing_email = db.query(User).filter(User.email == payload.email).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        name=payload.name,
        phone=payload.phone,
        email=payload.email,
        role=payload.role,
        password_hash=hash_password(payload.password) if payload.password else None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/send-otp", summary="Send OTP to phone number")
def send_otp(payload: OTPRequest, db: Session = Depends(get_db)):
    otp = generate_otp(payload.phone)
    # In production: integrate Twilio/MSG91 here
    # For development, return OTP directly
    print(f"[DEV] OTP for {payload.phone}: {otp}")
    return {"message": f"OTP sent to {payload.phone}", "dev_otp": otp}


@router.post("/verify-otp", response_model=TokenResponse, summary="Verify OTP and login")
def verify_otp_login(payload: OTPVerifyRequest, db: Session = Depends(get_db)):
    if not verify_otp(payload.phone, payload.otp):
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    user = db.query(User).filter(User.phone == payload.phone).first()
    if not user:
        # Auto-register
        user = User(name="New User", phone=payload.phone, is_verified=True)
        db.add(user)
        db.commit()
        db.refresh(user)

    user.is_verified = True
    user.last_login = datetime.utcnow()
    db.commit()

    token_data = {"sub": str(user.id), "role": user.role.value}
    return {
        "access_token": create_access_token(token_data),
        "refresh_token": create_refresh_token(token_data),
        "token_type": "bearer",
        "user": {"id": user.id, "name": user.name, "role": user.role.value},
    }


@router.post("/login", response_model=TokenResponse, summary="Login with phone + password")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone == payload.phone).first()
    if not user or not user.password_hash:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user.last_login = datetime.utcnow()
    db.commit()

    token_data = {"sub": str(user.id), "role": user.role.value}
    return {
        "access_token": create_access_token(token_data),
        "refresh_token": create_refresh_token(token_data),
        "token_type": "bearer",
        "user": {"id": user.id, "name": user.name, "role": user.role.value},
    }


@router.post("/google", response_model=TokenResponse, summary="Google Sign-In")
def google_login(payload: GoogleLoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.google_id == payload.google_id).first()
    if not user:
        user = db.query(User).filter(User.email == payload.email).first()
        if user:
            user.google_id = payload.google_id
        else:
            import random
            user = User(
                name=payload.name,
                email=payload.email,
                phone=f"+00{random.randint(1000000000, 9999999999)}",  # placeholder
                google_id=payload.google_id,
                avatar_url=payload.avatar_url,
                is_verified=True,
            )
            db.add(user)
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)

    token_data = {"sub": str(user.id), "role": user.role.value}
    return {
        "access_token": create_access_token(token_data),
        "refresh_token": create_refresh_token(token_data),
        "token_type": "bearer",
        "user": {"id": user.id, "name": user.name, "role": user.role.value},
    }


@router.post("/refresh", response_model=TokenResponse, summary="Refresh access token")
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    decoded = verify_token(payload.refresh_token)
    if not decoded or decoded.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user = db.query(User).filter(User.id == int(decoded["sub"])).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    token_data = {"sub": str(user.id), "role": user.role.value}
    return {
        "access_token": create_access_token(token_data),
        "refresh_token": create_refresh_token(token_data),
        "token_type": "bearer",
        "user": {"id": user.id, "name": user.name, "role": user.role.value},
    }


@router.get("/me", response_model=UserResponse, summary="Get current user profile")
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse, summary="Update user profile")
def update_profile(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for field, value in payload.dict(exclude_none=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/logout", summary="Logout (client-side token invalidation)")
def logout(current_user: User = Depends(get_current_user)):
    return {"message": "Logged out successfully"}
