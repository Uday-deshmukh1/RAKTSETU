# RaktSetu

API-backed blood-donation drive coordination: publish a drive, register with consent, confirm attendance, and record check-in using a donor receipt.

Built for HACKRONYX 2.0 by Team Vortex. The original team credited Devanshu for frontend work, Uday and Ayush for backend work, and Ayush for prediction, reminders and chat.

## Why this project exists

A registration total is not an attendance total. Organisers need capacity limits, a usable donor roster, and a reliable way to distinguish commitments from actual arrivals. RaktSetu connects those steps in one workflow.

## Demonstrate the complete workflow

1. Start the API and frontend using the commands below.
2. At `/`, create an organiser account and publish a drive.
3. Open its registration link in a separate browser session. Register a donor and confirm attendance from the receipt.
4. In the organiser session, choose **Manage attendance**. Check in the donor from the roster or paste the JSON printed below the donor's QR code.
5. Refresh both applications. Drive, donor and attendance records persist in the database; repeat check-ins are rejected.

The home page is connected to the API. The separate `/donor` and `/organizer` interfaces retain the original browser-local demonstration screens and are labelled as a UI demo in the home navigation.

## Technology and architecture

| Layer | Implementation |
| --- | --- |
| Interface | React 19, Vite, React Router, QRCodeSVG |
| API | FastAPI, Pydantic validation, SQLAlchemy |
| Database | SQLite by default; PostgreSQL configurable through `DATABASE_URL` |
| Authentication | bcrypt passwords; signed, expiring JWTs; database-backed organiser ownership checks |
| Attendance estimates | SciPy Beta distribution with hand-set signal weights |

```text
React connected workspace -> FastAPI /api/v1 -> SQLAlchemy -> SQLite/PostgreSQL
                           -> JWT role + resource ownership checks
```

Drive creation, donor registration, confirmation and attendance use real API requests. Donors receive a scoped session; knowing a phone number does not grant permission to overwrite an existing donor. Staff endpoints check the drive owner, and donor tokens cannot be used as staff credentials. Registration capacity is checked inside a database transaction with a drive lock.

## Local setup

Use Python 3.11+ and Node.js 22.12+ (Node.js 24 recommended). From the repository root, create a virtual environment and install the API dependencies:

```sh
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

No database account is required locally. Startup creates `backend/raktsetu.db` and a persistent random signing key in `backend/.raktsetu-secret`; both are ignored by Git. Run backend commands from `backend/`. API docs: http://127.0.0.1:8000/docs.

In another terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. The frontend defaults to `http://127.0.0.1:8000/api/v1`. Override `VITE_API_URL` using `frontend/.env.example` if needed. Optional backend settings are documented in `backend/.env.example`; production deployments must configure a stable random `SECRET_KEY`, explicit allowed origins, HTTPS and a backed-up database.

## Repository guide

| Path | Purpose |
| --- | --- |
| `frontend/src/LiveWorkspace.jsx` | Connected registration and organiser workflow |
| `frontend/src/pages/`, `context/`, `data/` | Original demo screens and fixtures |
| `backend/app/routers/` | HTTP endpoints and resource access checks |
| `backend/app/models/` | Persistent entities |
| `backend/app/core/` | Authentication and ownership dependencies |
| `backend/tests/test_api.py` | Database-backed API regression tests |

## Verification

```sh
# backend/, with its virtual environment activated
python -m unittest discover -s tests -v
# frontend/
npm run build
npx playwright install chromium
npm run test:browser
```

The browser test exercises the connected workflow against a disposable API database, including receipt and attendance persistence after refresh.

The integration suite covers the registration-to-dashboard workflow, capacity, consent withdrawal, repeated check-in, invalid input, private roster access and donor/staff privilege boundaries. Tests create a disposable SQLite database. PostgreSQL concurrency and deployed infrastructure need separate environment-specific verification.

## Scope and engineering tradeoffs

- The QR contains donor and drive IDs; check-in still requires the owning organiser's authenticated session. The connected screen accepts decoded QR content and roster check-in, not camera scanning.
- Donor sessions are stored in session storage. The latest receipt survives a tab refresh. Phone verification and lost-session recovery are not implemented, so this is a local demonstrator rather than an unattended public service.
- Communication consent currently belongs to the donor record and applies across that donor's registrations. Per-drive consent records are a future schema improvement.
- Reminder delivery is not connected to an SMS/email provider. Turnout estimates are heuristic, not a trained or clinically validated model.
- Medical eligibility and screening remain the responsibility of qualified camp staff. This application coordinates registration and attendance.
