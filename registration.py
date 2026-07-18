from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import (
    create_registration,
    get_registration,
    get_registration_by_email_or_cnic,
    update_personal_info,
    update_academic_info,
    update_program_info,
    submit_registration,
    is_registration_complete,
)
from app.schemas import (
    PersonalInfoRequest,
    AcademicInfoRequest,
    ProgramInfoRequest,
    RegistrationResponse,
    StartRegistrationResponse,
    ErrorResponse,
    ValidationErrorDetail,
)
from uuid import UUID

router = APIRouter(prefix="/registration", tags=["registration"])


def _validation_error_response(errors: list[ValidationErrorDetail], detail: str) -> tuple:
    """Return a 422 response with the consistent error shape."""
    response = ErrorResponse(detail=detail, errors=errors)
    return status.HTTP_422_UNPROCESSABLE_ENTITY, response


@router.post("/start", response_model=StartRegistrationResponse)
def start_registration(db: Session = Depends(get_db)):
    """Create a new draft registration and return its ID."""
    registration = create_registration(db)
    return StartRegistrationResponse(
        success=True,
        message="Draft registration created successfully",
        registration_id=registration.id,
    )


@router.patch("/{registration_id}/personal", response_model=RegistrationResponse)
def update_personal(registration_id: UUID, body: PersonalInfoRequest, db: Session = Depends(get_db)):
    """Validate and save personal info (Step 1)."""
    registration = get_registration(db, registration_id)
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )

    # Check for duplicate email or CNIC
    existing = get_registration_by_email_or_cnic(db, body.email, body.cnic)
    if existing and existing.id != registration_id:
        errors = []
        if existing.email == body.email:
            errors.append(ValidationErrorDetail(field="email", message="A registration with this email already exists"))
        if existing.cnic == body.cnic:
            errors.append(ValidationErrorDetail(field="cnic", message="A registration with this CNIC already exists"))
        status_code, response = _validation_error_response(errors, "Duplicate registration detected")
        raise HTTPException(status_code=status_code, detail=response.model_dump())

    registration = update_personal_info(db, registration_id, body.model_dump())
    return RegistrationResponse(**registration.__dict__)


@router.patch("/{registration_id}/academic", response_model=RegistrationResponse)
def update_academic(registration_id: UUID, body: AcademicInfoRequest, db: Session = Depends(get_db)):
    """Validate and save academic background (Step 2)."""
    registration = get_registration(db, registration_id)
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )

    registration = update_academic_info(db, registration_id, body.model_dump())
    return RegistrationResponse(**registration.__dict__)


@router.patch("/{registration_id}/program", response_model=RegistrationResponse)
def update_program(registration_id: UUID, body: ProgramInfoRequest, db: Session = Depends(get_db)):
    """Validate and save program selection (Step 3)."""
    registration = get_registration(db, registration_id)
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )

    registration = update_program_info(db, registration_id, body.model_dump())
    return RegistrationResponse(**registration.__dict__)


@router.get("/{registration_id}", response_model=RegistrationResponse)
def get_registration_by_id(registration_id: UUID, db: Session = Depends(get_db)):
    """Return the current saved state of a registration."""
    registration = get_registration(db, registration_id)
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )
    return RegistrationResponse(**registration.__dict__)


@router.post("/{registration_id}/submit", response_model=RegistrationResponse)
def submit(registration_id: UUID, db: Session = Depends(get_db)):
    """Validate all required fields and mark registration as submitted."""
    registration = get_registration(db, registration_id)
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )

    if registration.status == "submitted":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Registration has already been submitted",
        )

    if not is_registration_complete(registration):
        missing = []
        field_labels = {
            "full_name": "Full Name",
            "cnic": "CNIC",
            "date_of_birth": "Date of Birth",
            "email": "Email",
            "phone": "Phone",
            "previous_institution": "Previous Institution",
            "last_qualification": "Last Qualification",
            "grade_percentage": "Grade/Percentage",
            "department": "Department",
            "program": "Program",
            "intake_session": "Intake Session",
        }
        for attr, label in field_labels.items():
            val = getattr(registration, attr)
            if val is None or str(val).strip() == "":
                missing.append(ValidationErrorDetail(field=attr, message=f"{label} is required"))

        status_code, response = _validation_error_response(missing, "Incomplete registration — all fields are required before submission")
        raise HTTPException(status_code=status_code, detail=response.model_dump())

    registration = submit_registration(db, registration_id)
    return RegistrationResponse(**registration.__dict__)
