"""
Authentication Utilities
- Password hashing and verification
- JWT token creation and verification
- Password reset tokens
- Email verification tokens
- Email sending
"""

from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv
import re
from fastapi import HTTPException

# For email
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

load_dotenv()

# ============================================================================
# CONFIGURATION
# ============================================================================

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-super-secret-key-change-this")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
RESET_TOKEN_EXPIRE_MINUTES = 15
VERIFICATION_TOKEN_EXPIRE_HOURS = 24

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ============================================================================
# PASSWORD HASHING
# ============================================================================

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# ============================================================================
# ACCESS TOKEN (JWT)
# ============================================================================

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as e:
        raise JWTError(f"Invalid token: {str(e)}")

# ============================================================================
# PASSWORD RESET TOKEN
# ============================================================================

def create_password_reset_token(data: dict, expires_minutes: int = RESET_TOKEN_EXPIRE_MINUTES) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)

    to_encode.update({
        "exp": expire,
        "scope": "password_reset"
    })

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_password_reset_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if payload.get("scope") != "password_reset":
            raise JWTError("Invalid token scope")

        return payload

    except JWTError as e:
        raise JWTError(f"Invalid reset token: {str(e)}")

# ============================================================================
# EMAIL VERIFICATION TOKEN
# ============================================================================

def create_email_verification_token(email: str) -> str:
    """Create a token for email verification"""
    to_encode = {
        "email": email,
        "scope": "email_verification",
        "exp": datetime.now(timezone.utc) + timedelta(hours=VERIFICATION_TOKEN_EXPIRE_HOURS)
    }
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_email_verification_token(token: str) -> dict:
    """Verify email verification token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        if payload.get("scope") != "email_verification":
            raise JWTError("Invalid token scope")
        
        return payload
    
    except JWTError as e:
        raise JWTError(f"Invalid verification token: {str(e)}")

# ============================================================================
# PASSWORD VALIDATION
# ============================================================================

def validate_password_strength(password: str):
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long")

    if not re.search(r"[A-Z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one uppercase letter")

    if not re.search(r"[a-z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one lowercase letter")

    if not re.search(r"[0-9]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one number")

    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one special character")

# ============================================================================
# EMAIL SENDING
# ============================================================================

def send_verification_email(to_email: str, verification_link: str):
    """Send email verification link"""
    sender_email = os.getenv("EMAIL_USER")
    sender_password = os.getenv("EMAIL_PASS")

    if not sender_email or not sender_password:
        print("⚠️ Email credentials missing - verification link printed to console:")
        print(f"Verification link: {verification_link}")
        return

    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background:#f4f6f8; padding:20px;">
        <div style="max-width:600px; margin:auto; background:white; padding:30px; border-radius:8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="text-align:center; margin-bottom:30px;">
                <h1 style="color:#2563eb; margin:0;">FinSight</h1>
                <p style="color:#64748b; margin:5px 0;">AWS Cloud Cost Monitoring</p>
            </div>
            
            <h2 style="color:#1e293b; margin-bottom:20px;">Verify Your Email Address</h2>
            
            <p style="color:#475569; line-height:1.6;">
                Thank you for registering with FinSight! To complete your registration and start monitoring your AWS costs, 
                please verify your email address by clicking the button below:
            </p>
            
            <div style="text-align:center; margin:35px 0;">
                <a href="{verification_link}"
                   style="background:#2563eb; color:white; padding:14px 32px;
                          text-decoration:none; border-radius:6px; font-weight:600;
                          display:inline-block; font-size:16px;">
                   Verify Email Address
                </a>
            </div>
            
            <p style="font-size:14px; color:#64748b; line-height:1.6;">
                This verification link will expire in <strong>24 hours</strong>.
            </p>
            
            <p style="font-size:14px; color:#64748b; line-height:1.6;">
                If you didn't create an account with FinSight, you can safely ignore this email.
            </p>
            
            <hr style="border:none; border-top:1px solid #e2e8f0; margin:30px 0;">
            
            <p style="font-size:12px; text-align:center; color:#94a3b8;">
                © 2026 FinSight - Intelligent AWS Cloud Cost Monitoring
            </p>
        </div>
    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Verify Your FinSight Account"
    msg["From"] = f"FinSight <{sender_email}>"
    msg["To"] = to_email

    msg.attach(MIMEText(html_content, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, to_email, msg.as_string())
        print(f"✅ Verification email sent to {to_email}")
    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")
        print(f"Verification link: {verification_link}")


def send_email(to_email: str, reset_link: str):
    """Send password reset email"""
    sender_email = os.getenv("EMAIL_USER")
    sender_password = os.getenv("EMAIL_PASS")

    if not sender_email or not sender_password:
        raise Exception("Email credentials missing in .env")

    html_content = f"""
    <html>
    <body style="font-family: Arial; background:#f4f6f8; padding:20px;">
        <div style="max-width:500px; margin:auto; background:white; padding:25px; border-radius:8px;">
            <h2 style="color:#2563eb; text-align:center;">FinSight Password Reset</h2>
            <p>Hello,</p>
            <p>You requested to reset your password.</p>
            <div style="text-align:center; margin:30px 0;">
                <a href="{reset_link}"
                   style="background:#2563eb; color:white; padding:12px 20px;
                          text-decoration:none; border-radius:6px; font-weight:bold;">
                   Reset Password
                </a>
            </div>
            <p style="font-size:14px; color:#555;">
                This link expires in <b>15 minutes</b>.
            </p>
            <p style="font-size:13px; color:#888;">
                If you did not request this, ignore this email.
            </p>
            <hr>
            <p style="font-size:12px; text-align:center; color:#999;">
                © 2026 FinSight
            </p>
        </div>
    </body>
    </html>
    """

    msg = MIMEText(html_content, "html")
    msg["Subject"] = "FinSight Password Reset"
    msg["From"] = sender_email
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, msg.as_string())
