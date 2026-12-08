# RaktSetu

A blood-donation mobilisation prototype combining donor registration, organiser dashboards, QR check-in and turnout estimation.

**Project context:** HACKRONYX 2.0 final round · Team Vortex.

## The problem

Registration counts do not tell organisers how many donors will actually arrive. Planning also depends on confirmations, reminders, available time slots and check-in information. RaktSetu explores a coordinated workflow for those activities.

## Current implementation

| Area | Status |
| --- | --- |
| Donor interface | Drive browsing, registration, confirmation and assistant screens |
| Organiser interface | Drive management, donor lists, analytics, reminders and check-in screens |
| Frontend state | Mock fixtures and browser-local storage |
| Backend | FastAPI routes, SQLAlchemy models, JWT helpers and QR services |
| Turnout estimation | Beta-distribution-based scoring service with hand-set signal weights |
| End-to-end integration | Frontend context currently operates on demo data; API wiring remains work to complete |

The frontend starts with a demo donor identity. Role switching is a preview, not proof of authenticated access to the backend.

## Tech stack

| Layer | Technologies |
| --- | --- |
| Frontend | React 19, Vite 8, Tailwind CSS 4, React Router |
| Visualisation and QR | Recharts, qrcode.react, html5-qrcode |
| API | Python, FastAPI, Uvicorn, Pydantic |
| Persistence | PostgreSQL, SQLAlchemy, psycopg2 |
| Auth utilities | python-jose and passlib/bcrypt |
| Estimation | SciPy Beta distribution |

## Run the frontend demo

Use Node.js and npm compatible with the committed Vite version.

```sh
git clone https://github.com/Uday-deshmukh1/RAKTSETU.git
cd RAKTSETU/frontend
npm ci
npm run dev
```

Open the URL printed by Vite. The demo can be explored independently of the API.

## Run the backend

Install PostgreSQL and create a database for the application. From `backend/`, create and activate a Python virtual environment, then:

```sh
python -m pip install -r requirements.txt
```

Copy `backend/.env.example` to `backend/.env`. Set `DATABASE_URL` to the reachable database and replace `SECRET_KEY` with a strong local value. Check `CORS_ORIGINS` and `FRONTEND_URL` against your frontend address. Optional LLM and Supabase configuration is described in the example file.

From `backend/`:

```sh
uvicorn app.main:app --reload
```

- API explorer: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`
- Route prefix: `/api/v1`

Startup creates database tables through SQLAlchemy, so database access is required before the API can start successfully. Starting both services does not itself replace the frontend's mock state with API calls.

## Repository guide

| Path | Responsibility |
| --- | --- |
| [frontend/src/pages/](frontend/src/pages/) | Donor and organiser screens |
| [frontend/src/context/AppContext.jsx](frontend/src/context/AppContext.jsx) | Demo actions and browser storage |
| [frontend/src/data/mockData.js](frontend/src/data/mockData.js) | Example records |
| [frontend/README.md](frontend/README.md) | Frontend development guide |
| [backend/routes.md](backend/routes.md) | API contract |
| [backend/app/routers/](backend/app/routers/) | HTTP endpoints by module |
| [backend/app/models/](backend/app/models/) | Database models |
| [backend/app/schemas/](backend/app/schemas/) | Request/response models |
| [backend/app/services/](backend/app/services/) | Prediction, QR and audit logic |
| [backend/app/core/](backend/app/core/) | Authentication helpers and dependencies |

## Engineering focus

The prediction service updates an attendance probability using confirmation and engagement signals, then sums registration probabilities for a drive estimate. Its priors and weights are hand-set; the code does not establish trained-model accuracy or calibrated real-world turnout.

The next engineering milestone is a complete API-backed registration-to-check-in flow, followed by permission tests, durable audit behaviour and validation of turnout estimates.

## Development checks

From `frontend/`, use `npm run lint`, `npm run build` and `npm run preview`. For the backend, inspect the route contract and exercise the API against a disposable development database. These are suggested checks, not claims that the application has passed a full end-to-end test suite.

## Team and scope

The original project documentation assigns frontend work to Devanshu and backend work to Uday and Ayush, with prediction, reminders and chat assigned to Ayush.

RaktSetu focuses on mobilisation and attendance coordination. It does not provide medical eligibility decisions, screening, diagnosis, blood inventory management or medical records.
