# Mama's Kitchen Kolhapur — Python Backend

REST API backend for Mama's Kitchen (Kolhapur tiffin service), built with **Python + FastAPI + SQLAlchemy + SQLite**, with **Google Sheets sync** and an **owner dashboard**. Companion to the business website (mamaskitchenkolhapur.in) and tiffin app.

> Price note: the only confirmed price is **meals starting ₹46**. Weekly/monthly plan prices and individual item prices in seed data are **sample/configurable** (marked `is_sample_price`) until the owner confirms real prices.

## Architecture

```
Website / App (HTML, CSS, JS)
        |  HTTPS JSON (REST)
        v
FastAPI backend (Python)  ---->  SQLite database (orders, enquiries, menu)
        |---->  Google Sheets (optional sync: Orders + Enquiries tabs)
        |---->  WhatsApp (wa.me order link generator)
        `---->  /dashboard (owner dashboard, PIN protected)
```

## Run locally

```bash
cd mamas-kitchen-backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # edit ADMIN_PIN etc.
uvicorn app.main:app --reload
```

- API docs (Swagger): http://127.0.0.1:8000/docs
- Owner dashboard: http://127.0.0.1:8000/dashboard (enter ADMIN_PIN)
- Tests: `pytest -q`

## API

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/health` | – | Health check + sheets sync status |
| GET | `/menu` | – | Menu items (seeded real menu) |
| GET | `/plans` | – | Daily / weekly / monthly plans |
| POST | `/orders` | – | Create order (validated) |
| GET | `/orders` | Admin PIN header `X-Admin-Pin` | List orders (admin) |
| PATCH | `/orders/{id}/status` | Admin PIN | pending/confirmed/delivered/paid/cancelled |
| GET | `/orders/{id}/whatsapp-link` | – | wa.me link with order message |
| POST | `/enquiries` | – | Contact-form enquiry |
| GET | `/admin/stats` | Admin PIN | Totals, today's orders, revenue estimate, status counts |
| GET | `/dashboard` | PIN in page | Owner dashboard UI |

Example order:

```bash
curl -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" -d '{
  "customer_name": "Rahul Patil", "phone": "9876543210", "area": "Tarabai Park",
  "meal_type": "veg", "quantity": 1, "plan_type": "monthly"}'
```

## Google Sheets integration (optional)

Every new order/enquiry also appends a row to a Google Sheet (`Orders` / `Enquiries` tabs). If credentials are not configured, sync is skipped gracefully — orders never crash.

Setup:
1. Google Cloud Console → create project → enable **Google Sheets API** and **Google Drive API**.
2. Create a **service account**, create a JSON key, download it.
3. Create a Google Sheet, **share it** with the service-account email (Editor).
4. Set env vars (never commit them):
   - `GOOGLE_SHEET_ID` = id from the sheet URL (`.../spreadsheets/d/<ID>/edit`)
   - `GOOGLE_SHEETS_CREDENTIALS_JSON` = the JSON key contents (or a path to the key file)

## Owner dashboard

`/dashboard` shows total orders, today's orders, revenue estimate, pending/confirmed/delivered counts, recent orders with one-click status buttons, and the menu. Protected by `ADMIN_PIN` env var — **change the sample PIN in `.env` before deploying.**

## Deployment (free tiers)

- **Render**: Web Service → build `pip install -r requirements.txt`, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Note: free SQLite disk is ephemeral; use Render Postgres for persistence.
- **Railway**: deploy from GitHub, same start command; add env vars.
- **PythonAnywhere**: ASGI support is limited; prefer Render/Railway for FastAPI.
- Set env vars in the host dashboard: `ADMIN_PIN`, `WHATSAPP_NUMBER`, `GOOGLE_SHEET_ID`, `GOOGLE_SHEETS_CREDENTIALS_JSON`, `DATABASE_URL`.

## Project structure

```
app/main.py       API routes        app/models.py    DB tables
app/schemas.py    Validation        app/database.py  SQLite/SQLAlchemy setup
app/sheets.py     Google Sheets     app/dashboard.py Owner dashboard HTML
tests/test_api.py Pytest tests
```

## Resume bullets

- Built a REST API backend in **Python (FastAPI)** for a Kolhapur tiffin business: menu, plans, order management, enquiries, and WhatsApp order-link generation, with Pydantic validation and SQLite via SQLAlchemy.
- Integrated **Google Sheets API (gspread, service account)** so every order/enquiry auto-syncs to a spreadsheet for the owner, with graceful fallback when credentials are absent.
- Developed a PIN-protected **owner dashboard** (order stats, revenue estimate, status management) served by the backend; wrote pytest tests covering order flow, validation, auth, and sync-disabled paths.
- Designed for free-tier deployment (Render/Railway) with environment-variable configuration and CORS for the static business website.

## Interview Q&A

**Why FastAPI?** Modern Python framework: automatic Swagger docs, type-based validation with Pydantic, fast (ASGI), clean code that's easy to explain.
**What is REST here?** Resources (`/orders`, `/menu`) with HTTP verbs: GET read, POST create, PATCH update status; JSON in/out; proper status codes (201 created, 401 unauthorized, 404, 422 validation).
**Database choice?** SQLite for simplicity/zero setup; SQLAlchemy ORM means switching to PostgreSQL later is just changing `DATABASE_URL`.
**Validation?** Pydantic schemas: meal_type must be veg/non-veg, quantity 1–100, phone at least 10 digits — invalid requests get 422 automatically.
**Google Sheets sync failure handling?** Wrapped in try/except + env check: if Sheets is down or unconfigured, the order still saves in SQLite and sync is logged/skipped.
**Security?** Admin endpoints + dashboard require `ADMIN_PIN` header; secrets only in env vars, never in code/Git. Next step would be proper JWT auth.
**Honest status?** Backend developed and tested locally, ready to deploy; website domain registered, deployment pending KYC/hosting.
