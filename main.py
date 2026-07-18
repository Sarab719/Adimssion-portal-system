from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from app.database import Base, engine
from app.routers.registration import router as registration_router
from app.routers.auth import router as auth_router
from app.schemas import ErrorResponse, ValidationErrorDetail
from pydantic import ValidationError
import os

# Create all tables
# Create tables lazily on startup
import sys
try:
    for tbl in Base.metadata.sorted_tables:
        tbl.create(engine, checkfirst=True)
except Exception as e:
    print(f"Warning: Could not auto-create tables: {e}", file=sys.stderr)
    print("Run: python -c 'from app.database import Base, engine; Base.metadata.create_all(bind=engine)'", file=sys.stderr)

app = FastAPI(title="Student Registration Flow", version="1.0.0")

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(registration_router)


# Serve static frontend
@app.get("/")
def serve_login():
    static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "login.html")
    return FileResponse(static_path)


@app.get("/register")
def serve_register():
    static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "login.html")
    return FileResponse(static_path)


@app.get("/reset-password")
def serve_reset_password():
    static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "login.html")
    return FileResponse(static_path)


@app.get("/applicants/dashboard")
def serve_applicant_dashboard():
    static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "applicant-dashboard.html")
    return FileResponse(static_path)


@app.get("/staff/dashboard")
def serve_staff_dashboard():
    static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "staff-dashboard.html")
    return FileResponse(static_path)


@app.get("/registration")
def serve_registration_form():
    static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "index.html")
    return FileResponse(static_path)


# Override FastAPI's default 422 handler to return consistent error shape
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        field = error.get("loc", [])
        # Skip the "body" prefix if present
        field_parts = [str(f) for f in field if f != "body"]
        field_name = field_parts[-1] if field_parts else "unknown"
        msg = error.get("msg", "Invalid value")
        # Clean up Pydantic's verbose message
        if msg.startswith("Value error, "):
            msg = msg[len("Value error, "):]
        errors.append(ValidationErrorDetail(field=field_name, message=msg))

    response = ErrorResponse(detail="Validation failed", errors=errors)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=response.model_dump(),
    )

# Also handle plain Pydantic ValidationError for any other cases
@app.exception_handler(ValidationError)
async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
    errors = []
    for error in exc.errors():
        field = error.get("loc", [])
        field_parts = [str(f) for f in field if f != "body"]
        field_name = field_parts[-1] if field_parts else "unknown"
        msg = error.get("msg", "Invalid value")
        if msg.startswith("Value error, "):
            msg = msg[len("Value error, "):]
        errors.append(ValidationErrorDetail(field=field_name, message=msg))

    response = ErrorResponse(detail="Validation failed", errors=errors)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=response.model_dump(),
    )


@app.get("/health")
def health_check():
    return {"status": "ok"}
