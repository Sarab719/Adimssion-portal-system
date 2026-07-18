from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models import Registration, RegistrationStatus
from uuid import UUID


def create_registration(db: Session) -> Registration:
    """Create a new draft registration and return it."""
    registration = Registration()
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return registration


def get_registration(db: Session, registration_id: UUID) -> Registration | None:
    """Get a registration by ID."""
    return db.query(Registration).filter(Registration.id == registration_id).first()


def get_registration_by_email_or_cnic(db: Session, email: str, cnic: str) -> Registration | None:
    """Check if a registration already exists with the given email or CNIC."""
    return db.query(Registration).filter(
        or_(
            Registration.email == email,
            Registration.cnic == cnic
        )
    ).filter(Registration.status == RegistrationStatus.SUBMITTED).first()


def update_personal_info(db: Session, registration_id: UUID, data: dict) -> Registration | None:
    """Update personal info fields for a registration."""
    registration = get_registration(db, registration_id)
    if not registration:
        return None
    for key, value in data.items():
        setattr(registration, key, value)
    registration.current_step = 2
    db.commit()
    db.refresh(registration)
    return registration


def update_academic_info(db: Session, registration_id: UUID, data: dict) -> Registration | None:
    """Update academic info fields for a registration."""
    registration = get_registration(db, registration_id)
    if not registration:
        return None
    for key, value in data.items():
        setattr(registration, key, value)
    registration.current_step = 3
    db.commit()
    db.refresh(registration)
    return registration


def update_program_info(db: Session, registration_id: UUID, data: dict) -> Registration | None:
    """Update program selection fields for a registration."""
    registration = get_registration(db, registration_id)
    if not registration:
        return None
    for key, value in data.items():
        setattr(registration, key, value)
    registration.current_step = 4
    db.commit()
    db.refresh(registration)
    return registration


def submit_registration(db: Session, registration_id: UUID) -> Registration | None:
    """Mark a registration as submitted."""
    registration = get_registration(db, registration_id)
    if not registration:
        return None
    registration.status = RegistrationStatus.SUBMITTED
    registration.current_step = 4
    db.commit()
    db.refresh(registration)
    return registration


def is_registration_complete(registration: Registration) -> bool:
    """Check if all required fields across all three steps are filled."""
    required_fields = [
        registration.full_name,
        registration.cnic,
        registration.date_of_birth,
        registration.email,
        registration.phone,
        registration.previous_institution,
        registration.last_qualification,
        registration.grade_percentage,
        registration.department,
        registration.program,
        registration.intake_session,
    ]
    return all(field is not None and str(field).strip() != "" for field in required_fields)
