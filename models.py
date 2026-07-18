from sqlalchemy import Column, String, Integer, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from app.database import Base


class RegistrationStatus:
    DRAFT = "draft"
    SUBMITTED = "submitted"


class Registration(Base):
    __tablename__ = "registrations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = Column(String, nullable=False, default=RegistrationStatus.DRAFT)
    current_step = Column(Integer, nullable=False, default=1)

    # Personal Info
    full_name = Column(String(255), nullable=True)
    cnic = Column(String(13), nullable=True)
    date_of_birth = Column(String(10), nullable=True)  # stored as YYYY-MM-DD
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)

    # Academic Background
    previous_institution = Column(String(255), nullable=True)
    last_qualification = Column(String(100), nullable=True)
    grade_percentage = Column(String(10), nullable=True)

    # Program Selection
    department = Column(String(100), nullable=True)
    program = Column(String(100), nullable=True)
    intake_session = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String, nullable=False, default="applicant")  # "applicant" or "staff"
    phone = Column(String(20), nullable=True)
    is_active = Column(String, nullable=False, default="true")  # stored as string for SQLite compat
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
