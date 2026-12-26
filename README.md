# Mama's Kitchen — Tiffin Service App & Website

A small full-stack project built for **Mama's Kitchen (Mess)**, a real home-style
tiffin (meal-box) service in **Kolhapur, Maharashtra, India**, serving veg and
non-veg meals to office workers and students. Meals start at ₹46.

The project has two parts:

- **`website/`** — a one-page static business website (single `index.html`,
  inline CSS, no build step): menu, daily/weekly/monthly plans, delivery areas,
  Google rating, and WhatsApp order buttons.
- **`backend/`** — a Python **FastAPI** REST API: menu, plans, order management,
  customer enquiries, WhatsApp order-link generation, optional Google Sheets
  sync, and a PIN-protected owner dashboard.

## Features

- 🍱 Menu & plan listing (daily / weekly / monthly tiffin plans)
- 🧾 Order creation with validation (Pydantic), order status flow
  (pending → confirmed → delivered → paid / cancelled)
- 💬 WhatsApp deep-link generation (`wa.me`) with a pre-filled order message —
  customers order in the channel they already use
- 📊 Owner dashboard at `/dashboard`: total/today's orders, revenue estimate,
  status counts, one-click status updates (PIN-protected)
- 📗 Optional **Google Sheets sync**: every order/enquiry is appended to a
  spreadsheet for the owner, with graceful fallback when not configured
- ✅ Pytest test suite covering the order flow, validation, admin auth, and
  sync-disabled paths

## Tech stack

| Layer | Tech |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite via SQLAlchemy ORM (switchable to PostgreSQL via `DATABASE_URL`) |
| Validation | Pydantic |
| Sheets sync | gspread + google-auth (service account) |
| Frontend | HTML, CSS, vanilla JS (single file, Google Fonts only) |
| Tests | pytest + httpx |

## Screenshots

> Screenshots coming soon. In the meantime:
> - **Website:** hero section with WhatsApp CTA, menu cards, plan cards
>   (Daily / Weekly / Monthly), delivery-area list, and contact footer.
> - **Owner dashboard:** stat cards (total orders, today's orders, revenue
>   estimate), recent-orders table with status buttons, and the menu list.
> - **API docs:** FastAPI's built-in Swagger UI at `/docs`.

## Run locally

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # set ADMIN_PIN and WHATSAPP_NUMBER
uvicorn app.main:app --reload
```

- API docs: http://127.0.0.1:8000/docs
- Owner dashboard: http://127.0.0.1:8000/dashboard
- Tests: `pytest -q`

Open `website/index.html` in a browser to view the site.

### Configuration (environment variables)

| Variable | Purpose |
|---|---|
| `ADMIN_PIN` | PIN for admin endpoints + dashboard (**change the sample value**) |
| `WHATSAPP_NUMBER` | Business WhatsApp number, country code + number, digits only |
| `DATABASE_URL` | Optional; defaults to local SQLite |
| `GOOGLE_SHEET_ID` | Optional; enables Google Sheets sync |
| `GOOGLE_SHEETS_CREDENTIALS_JSON` | Optional; service-account JSON (string or file path) |

Secrets live only in `.env` / host env vars — never in code. See
`backend/.env.example` and `backend/README.md` for the full API reference,
Sheets setup, and deployment notes (Render / Railway free tiers).

## Honest status

- Built for a real family-run tiffin business; the owner uses WhatsApp and a
  Google Sheet day-to-day today.
- **Not deployed yet** — backend runs and is tested locally; website is ready
  to host (domain registered, hosting/DNS pending).
- The only confirmed price is **meals starting at ₹46**. Weekly/monthly plan
  prices and individual item prices in seed data are **sample/configurable**
  (flagged `is_sample_price`) until finalised by the owner.
- No customer data is in this repo; the WhatsApp number in backend config is a
  placeholder (`91XXXXXXXXXX`) — set your own via `WHATSAPP_NUMBER`.

## Roadmap

- [ ] Deploy backend + website, connect custom domain
- [ ] Replace sample prices with final plan prices
- [ ] JWT auth for admin (replacing PIN)
- [ ] Customer-facing ordering UI connected to the API
- [ ] Membership tracking (renewals, payments) in the dashboard

## License

MIT — see [LICENSE](LICENSE).
