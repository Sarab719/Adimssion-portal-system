from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import (
    RegisterRequest,
    LoginRequest,
    LoginResponse,
    UserResponse,
    PasswordResetRequest,
    PasswordResetConfirmRequest,
    PasswordResetResponse,
    ChangePasswordRequest,
    ValidationErrorDetail,
)
from app.auth_utils import (
    hash_password,
    verify_password,
    create_access_token,
    create_password_reset_token,
    decode_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user (applicant or staff)."""
    # Check if email already exists
    existing = db.query(User).filter(User.email == body.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    user = User(
        email=body.email,
        hashed_password=hash_password(body.password),
        full_name=body.full_name,
        role=body.role,
        phone=body.phone,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        phone=user.phone,
        created_at=user.created_at,
    )


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate a user and return a JWT token."""
    user = db.query(User).filter(User.email == body.email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token(data={"sub": str(user.id), "role": user.role})

    return LoginResponse(
        success=True,
        message="Login successful",
        access_token=token,
        role=user.role,
        email=user.email,
        full_name=user.full_name,
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get the currently authenticated user's profile."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        phone=current_user.phone,
        created_at=current_user.created_at,
    )


@router.post("/password-reset", response_model=PasswordResetResponse)
def request_password_reset(body: PasswordResetRequest, db: Session = Depends(get_db)):
    """Request a password reset token for the given email."""
    user = db.query(User).filter(User.email == body.email).first()

    if not user:
        # Don't reveal whether the email exists or not (security best practice)
        return PasswordResetResponse(
            success=True,
            message="If an account with this email exists, a reset token has been generated.",
        )

    # Generate a reset token
    reset_token = create_password_reset_token(data={"sub": str(user.id), "email": user.email})

    # In production: send this token via email
    # For this module (no email sending): return the token directly
    return PasswordResetResponse(
        success=True,
        message="Password reset token generated. Use this token to reset your password.",
        reset_token=reset_token,
    )


@router.post("/password-reset/confirm")
def confirm_password_reset(body: PasswordResetConfirmRequest, db: Session = Depends(get_db)):
    """Use a reset token to set a new password."""
    payload = decode_token(body.token)

    if not payload or payload.get("type") != "password_reset":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    user_id = payload.get("sub")
    from uuid import UUID
    user = db.query(User).filter(User.id == UUID(user_id)).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    user.hashed_password = hash_password(body.new_password)
    db.commit()
    db.refresh(user)

    return {"success": True, "message": "Password has been reset successfully"}


@router.post("/change-password")
def change_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Change password for the currently authenticated user."""
    if not verify_password(body.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect",
        )

    current_user.hashed_password = hash_password(body.new_password)
    db.commit()
    db.refresh(current_user)

    return {"success": True, "message": "Password changed successfully"}
