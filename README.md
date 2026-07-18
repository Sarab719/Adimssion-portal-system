# Student Registration Flow

A multi-step student registration module for the University Admissions Portal (SafeX Solutions — Group 20). Applicants register through a 4-step flow with server-side validation at each step.

## What It Does

- Step 1: **Personal Info** — name, CNIC, DOB, email, phone
- Step 2: **Academic Background** — institution, qualification, grade
- Step 3: **Program Selection** — department, program, intake session
- Step 4: **Review & Submit** — confirm data, submit registration

Each step is validated server-side. Progress is saved as a draft so the applicant can resume. On submission, all required fields are checked and the status flips to `submitted`. Duplicate registrations by email or CNIC are rejected.

## Quick Start

### 1. Install Dependencies

```bash
cd registration-flow
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Copy the example env file
cp .env.example .env

# Edit .env with your PostgreSQL connection string
# Default: postgresql://postgres:postgres@localhost:5432/admissions

# Create the database (in psql):
# CREATE DATABASE admissions;
```

Tables are created automatically when the app starts.

### 3. Run the Server

```bash
uvicorn app.main:app --reload --port 8000
```

### 4. View the UI

Open your browser to [http://localhost:8000](http://localhost:8000). The static frontend (`static/index.html`) is served automatically.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/registration/start` | Create a new draft registration |
| `PATCH` | `/registration/{id}/personal` | Save Step 1 (personal info) |
| `PATCH` | `/registration/{id}/academic` | Save Step 2 (academic background) |
| `PATCH` | `/registration/{id}/program` | Save Step 3 (program selection) |
| `GET` | `/registration/{id}` | Get current registration state |
| `POST` | `/registration/{id}/submit` | Submit the registration |

All endpoints return consistent JSON shapes:
- **Success**: `RegistrationResponse` with all fields
- **Validation Error**: `422` with `{ detail: "...", errors: [{ field, message }] }`

## Validation Rules

| Field | Rule |
|-------|------|
| Email | Valid email format |
| CNIC | Exactly 13 digits |
| Phone | 10-15 digits (optional + prefix) |
| DOB | Age between 16 and 45 |
| Qualification | Must be one of: SSC, HSSC, O-Levels, A-Levels, etc. |
| Department | Must match allowed department list |
| Program | Must be one of: BS, BSc, BE, BA, BBA, BPharm, MBBS |
| Intake Session | Must be one of: Fall 2026, Spring 2027, Fall 2027, Spring 2028 |
| Submit | All fields across all 3 steps must be present |
| Duplicates | No duplicate email or CNIC among submitted registrations |

## Run Tests

```bash
# Uses an in-memory SQLite database (no PostgreSQL needed for tests)
cd registration-flow
pytest tests/test_registration.py -v
```

Tests cover:
1. Happy path full flow
2. Missing required field on submit
3. Invalid CNIC format
4. Invalid email format
5. Duplicate registration (email)
6. Duplicate registration (CNIC)
7. Invalid department
8. Invalid date of birth (too young)
9. Non-existent registration (404)
10. Double submit prevention
11. Invalid grade percentage
12. Invalid intake session

## Project Structure

```
registration-flow/
├── app/
│   ├── main.py            # FastAPI app, CORS, static file serving
│   ├── database.py        # SQLAlchemy engine and session
│   ├── models.py          # Registration ORM model
│   ├── schemas.py         # Pydantic request/response models
│   ├── crud.py            # Database operations
│   └── routers/
│       └── registration.py # All registration endpoints
├── tests/
│   └── test_registration.py # 12 test cases
├── static/
│   └── index.html         # Single-page frontend (vanilla JS)
├── requirements.txt
├── .env
└── README.md
```
