# Taxi Booking WhatsApp Automation System

Monorepo with:

- `backend/`: FastAPI + PostgreSQL + WebSockets + WhatsApp Business webhook
- `frontend/`: React (Vite) driver + admin dashboards
- `deploy/`: Docker Compose for local/cloud deployment

## Quick start (local, Docker)

1. Copy env:
   - `Copy-Item backend/.env.example backend/.env`
2. Start:
   - `cd deploy; docker compose up --build`
3. Backend:
   - http://localhost:8000/docs
4. Frontend:
   - http://localhost:5173

## Quick start (local, Python)

1. Create venv + install:
   - `cd backend`
   - Recommended on Windows: use Python `3.12.x` (Python `3.13.x` may require MSVC to build `greenlet`)
   - `py -3.12 -m venv .venv`
   - `.\.venv\Scripts\Activate.ps1`
   - `pip install -r requirements.txt -r requirements-local.txt`
2. Run (SQLite):
   - `.\run_local.ps1`
3. Open:
   - http://127.0.0.1:8000/docs

Note: On Windows + Python `3.13.x`, `greenlet` (required by SQLAlchemy async) and `asyncpg` may require Microsoft C++ Build Tools. Easiest fix: use Python `3.12.x` for local runs.

## WhatsApp Webhook

- Verify URL: `GET /webhook/whatsapp`
- Message webhook: `POST /webhook/whatsapp`

Set these env vars in `backend/.env`:

- `WHATSAPP_VERIFY_TOKEN`
- `WHATSAPP_ACCESS_TOKEN`
- `WHATSAPP_PHONE_NUMBER_ID`

## Demo flow

Customer sends `Hi` → menu → book taxi → pickup/drop/time → fare estimate → confirm → nearest driver notified over WebSocket → driver accepts → customer gets confirmation.

## Frontend (local)

1. Start backend first (Python or Docker).
2. Install + run:
   - `cd frontend`
   - `npm install`
   - `npm run dev -- --host 127.0.0.1 --port 5173`
3. Open:
   - http://127.0.0.1:5173

Optional env:
- `Copy-Item frontend/.env.example frontend/.env`
