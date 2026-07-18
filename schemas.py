from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import Optional, Dict, List, Any
from datetime import datetime, date
from uuid import UUID
import re


class ValidationErrorDetail(BaseModel):
    field: str
    message: str


class ErrorResponse(BaseModel):
    detail: str
    errors: List[ValidationErrorDetail] = []


class SuccessResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None


class PersonalInfoRequest(BaseModel):
    full_name: str
    cnic: str
    date_of_birth: str
    email: str
    phone: str

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) < 2:
            raise ValueError("Full name must be at least 2 characters long")
        return v

    @field_validator("cnic")
    @classmethod
    def validate_cnic(cls, v: str) -> str:
        v = v.strip().replace("-", "").replace(" ", "")
        if not re.match(r"^\d{13}$", v):
            raise ValueError("CNIC must be exactly 13 digits")
        return v

    @field_validator("date_of_birth")
    @classmethod
    def validate_date_of_birth(cls, v: str) -> str:
        try:
            dob = datetime.strptime(v.strip(), "%Y-%m-%d").date()
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 16 or age > 45:
                raise ValueError("Applicant age must be between 16 and 45 years")
        except ValueError as e:
            if "Applicant age" in str(e):
                raise
            raise ValueError("Date of birth must be in YYYY-MM-DD format")
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip()
        pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid email format")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        v = v.strip()
        cleaned = v.replace("-", "").replace(" ", "")
        if not re.match(r"^\+?\d{10,15}$", cleaned):
            raise ValueError("Phone number must be 10-15 digits (optionally prefixed with +)")
        return v


class AcademicInfoRequest(BaseModel):
    previous_institution: str
    last_qualification: str
    grade_percentage: str

    @field_validator("previous_institution")
    @classmethod
    def validate_institution(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) < 2:
            raise ValueError("Institution name must be at least 2 characters long")
        return v

    @field_validator("last_qualification")
    @classmethod
    def validate_qualification(cls, v: str) -> str:
        v = v.strip()
        allowed = ["SSC", "HSSC", "O-Levels", "A-Levels", "Intermediate", "High School", "Matric", "FSc", "ICS", "FA", "Other"]
        if v not in allowed:
            raise ValueError(f"Qualification must be one of: {', '.join(allowed)}")
        return v

    @field_validator("grade_percentage")
    @classmethod
    def validate_grade(cls, v: str) -> str:
        v = v.strip()
        try:
            grade = float(v)
            if grade < 0 or grade > 100:
                raise ValueError("Grade/percentage must be between 0 and 100")
        except ValueError as e:
            if "Grade/percentage" in str(e):
                raise
            raise ValueError("Grade/percentage must be a valid number")
        return v


class ProgramInfoRequest(BaseModel):
    department: str
    program: str
    intake_session: str

    @field_validator("department")
    @classmethod
    def validate_department(cls, v: str) -> str:
        v = v.strip()
        allowed = [
            "Computer Science", "Software Engineering", "Information Technology",
            "Electrical Engineering", "Mechanical Engineering", "Civil Engineering",
            "Biomedical Engineering", "Chemical Engineering",
            "Business Administration", "Accounting", "Finance",
            "Psychology", "Sociology", "English", "Mathematics", "Physics",
            "Biology", "Chemistry", "Pharmacy", "Medicine"
        ]
        if v not in allowed:
            raise ValueError(f"Department must be one of: {', '.join(allowed)}")
        return v

    @field_validator("program")
    @classmethod
    def validate_program(cls, v: str) -> str:
        v = v.strip()
        allowed = ["BS", "BSc", "BE", "BA", "BBA", "BPharm", "MBBS"]
        if v not in allowed:
            raise ValueError(f"Program must be one of: {', '.join(allowed)}")
        return v

    @field_validator("intake_session")
    @classmethod
    def validate_session(cls, v: str) -> str:
        v = v.strip()
        allowed = ["Fall 2026", "Spring 2027", "Fall 2027", "Spring 2028"]
        if v not in allowed:
            raise ValueError(f"Intake session must be one of: {', '.join(allowed)}")
        return v


class RegistrationResponse(BaseModel):
    id: UUID
    status: str
    current_step: int
    full_name: Optional[str] = None
    cnic: Optional[str] = None
    date_of_birth: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    previous_institution: Optional[str] = None
    last_qualification: Optional[str] = None
    grade_percentage: Optional[str] = None
    department: Optional[str] = None
    program: Optional[str] = None
    intake_session: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class StartRegistrationResponse(BaseModel):
    success: bool
    message: str
    registration_id: UUID


# ============================================================
# Auth / User Schemas
# ============================================================

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "applicant"
    phone: Optional[str] = None

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip()
        pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid email format")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        v = v.strip().lower()
        if v not in ("applicant", "staff"):
            raise ValueError("Role must be either 'applicant' or 'staff'")
        return v

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) < 2:
            raise ValueError("Full name must be at least 2 characters long")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip()
        pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid email format")
        return v


class LoginResponse(BaseModel):
    success: bool
    message: str
    access_token: str
    token_type: str = "bearer"
    role: str
    email: str
    full_name: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: str
    phone: Optional[str] = None
    created_at: datetime


class PasswordResetRequest(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip()
        pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid email format")
        return v


class PasswordResetConfirmRequest(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class PasswordResetResponse(BaseModel):
    success: bool
    message: str
    reset_token: Optional[str] = None  # In dev mode only; in production this would be sent via email


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v
