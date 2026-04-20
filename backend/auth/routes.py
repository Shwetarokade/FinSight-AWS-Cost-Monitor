from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models.db_models as db_models
import re
import os
from jose import JWTError

from auth.utils import (
    hash_password, verify_password, create_access_token,
    create_email_verification_token, verify_email_verification_token,
    send_verification_email
)

router = APIRouter()

# Get frontend URL from environment or use default
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


# Add OPTIONS handler for CORS preflight
@router.options("/register")
@router.options("/login")
@router.options("/verify-email")
async def options_handler():
    """Handle CORS preflight requests"""
    return {}


def validate_email(email: str) -> bool:
    """Validate email format"""
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_pattern, email) is not None


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password strength
    Returns: (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character (!@#$%^&*(),.?\":{}|<>)"
    
    return True, ""


@router.post("/register")
def register(data: dict, db: Session = Depends(get_db)):
    # Validate email format
    if not validate_email(data["email"]):
        raise HTTPException(status_code=400, detail="Invalid email format")
    
    # Validate password strength
    is_valid, error_msg = validate_password(data["password"])
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # Check if user already exists
    user = db.query(db_models.Client).filter_by(email=data["email"]).first()

    if user:
        raise HTTPException(status_code=400, detail="User already exists")

    # Create verification token
    verification_token = create_email_verification_token(data["email"])
    
    # Create new user (not verified yet)
    new_user = db_models.Client(
        name=data["name"],
        email=data["email"],
        password=hash_password(data["password"]),
        organization=data["organization"],
        email_verified=0,
        verification_token=verification_token
    )

    db.add(new_user)
    db.commit()
    
    # Send verification email
    verification_link = f"{FRONTEND_URL}/verify-email?token={verification_token}"
    try:
        send_verification_email(data["email"], verification_link)
    except Exception as e:
        print(f"Failed to send verification email: {str(e)}")
        # Don't fail registration if email fails

    return {
        "message": "Registration successful! Please check your email to verify your account.",
        "email_sent": True
    }


@router.get("/verify-email")
def verify_email(token: str, db: Session = Depends(get_db)):
    """Verify user's email address"""
    try:
        # Verify token
        payload = verify_email_verification_token(token)
        email = payload.get("email")
        
        if not email:
            raise HTTPException(status_code=400, detail="Invalid verification token")
        
        # Find user
        user = db.query(db_models.Client).filter_by(email=email).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if user.email_verified == 1:
            return {"message": "Email already verified", "already_verified": True}
        
        # Mark email as verified
        user.email_verified = 1
        user.verification_token = None
        db.commit()
        
        return {"message": "Email verified successfully! You can now log in.", "verified": True}
    
    except JWTError:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login")
def login(data: dict, db: Session = Depends(get_db)):
    user = db.query(db_models.Client).filter_by(email=data["email"]).first()

    if not user or not verify_password(data["password"], user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Check if email is verified
    if user.email_verified == 0:
        raise HTTPException(
            status_code=403, 
            detail="Please verify your email before logging in. Check your inbox for the verification link."
        )

    token = create_access_token({"sub": str(user.id)})

    return {
    "access_token": token,
    "user": {
        "email": user.email,
        "name": user.name
    }
}