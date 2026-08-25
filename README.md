# Finance Super App

A personal + family net worth tracker: add stocks, ETFs, crypto, cash, and real
estate; search live ticker symbols; see combined household net worth across
you and your spouse (or any other family members).

**Stack**
- Frontend: React 18 + Vite, served by Nginx in production
- Backend: FastAPI (Python) + SQLAlchemy
- Database: SQL Server (via `pyodbc`), with SQLite as a zero-setup local fallback
- Reverse proxy: Nginx (`/api/*` → FastAPI, everything else → the React app)
- Auth: JWT (email + password)
- Live prices: Yahoo Finance (via `yfinance` + symbol search API), no API key required

---

## 1. Quick start with Docker (recommended)

This spins up SQL Server, the FastAPI backend, and the Nginx-served frontend together.

```bash
docker compose up --build
```

Then open **http://localhost** in your browser. The first run creates the
`financedb` database automatically and creates all tables on backend startup.

- Frontend: http://localhost
- Backend API docs (Swagger): http://localhost:8000/docs
- SQL Server: localhost:1433 (user `sa`, password `YourStrong!Passw0rd` — **change this** via the `MSSQL_SA_PASSWORD` / `DATABASE_URL` env vars before any real use)

To stop everything: `docker compose down` (add `-v` to also wipe the SQL Server data volume).

### Change the default secrets
Before using this for real financial data, set your own values (e.g. in a `.env`
file next to `docker-compose.yml`, or directly in the compose file):
- `SECRET_KEY` — JWT signing secret
- `MSSQL_SA_PASSWORD` / the password embedded in `DATABASE_URL` — SQL Server `sa` password

---

## 2. Running locally without Docker

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env — either point DATABASE_URL at a real SQL Server instance,
# or use the commented-out SQLite line for zero-setup local dev.
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

> **SQL Server driver note:** `pyodbc` requires the Microsoft ODBC Driver 17
> for SQL Server to be installed on your machine (already handled inside the
> Docker image). See Microsoft's install docs for macOS/Linux/Windows if
> running outside Docker.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 — Vite proxies `/api/*` to `http://localhost:8000` in dev (see `vite.config.js`).

---

## 3. Using the app

1. **Register** — creates your login and automatically adds a "self" family member.
2. **Family tab** — add your spouse (or kids) as additional family members. Each one gets their own holdings that roll up into the combined total.
3. **Holdings tab → "Add holding"**:
   - **Search stock / ETF / crypto** — type a ticker or company name (e.g. `AAPL`, `Apple`, `BTC-USD`), pick a result, enter quantity + optional avg. cost.
   - **Cash / Real Estate / Other** — manual entry where "quantity" is treated as the current dollar value (e.g. your home's appraised value, a savings account balance).
4. **Dashboard** — total family net worth, gain/loss, breakdown by member and by asset type, with charts. Click **Refresh prices** to force a live re-fetch (prices are otherwise cached for 5 minutes).

---

## 4. Project structure

```
finance-superapp/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app + startup (creates tables)
│   │   ├── models.py          # SQLAlchemy ORM models
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── database.py        # Engine/session (SQL Server or SQLite)
│   │   ├── auth.py             # JWT + password hashing
│   │   ├── market_data.py     # Yahoo Finance search + price fetch
│   │   ├── valuation.py       # Price-cache + holding valuation logic
│   │   ├── config.py          # Settings (env-driven)
│   │   └── routers/           # auth, family, assets, holdings, portfolio
│   ├── scripts/init_db.py     # Creates the SQL Server database on first boot
│   ├── sql/schema.sql         # Manual DDL reference (optional, app auto-creates tables)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/              # Login, Register, Dashboard, Holdings, Family
│   │   ├── components/         # Layout, AddHoldingModal
│   │   ├── api/client.js       # Axios instance w/ JWT interceptor
│   │   ├── AuthContext.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile              # Multi-stage build → served by Nginx
├── nginx/nginx.conf            # Reverse proxy: /api/* -> backend, else -> React SPA
└── docker-compose.yml          # SQL Server + backend + frontend/nginx
```

## 5. API overview

| Method | Path                     | Description                              |
|--------|---------------------------|-------------------------------------------|
| POST   | `/auth/register`          | Create account (+ auto "self" member)     |
| POST   | `/auth/login`              | Get JWT access token                      |
| GET    | `/auth/me`                  | Current user                              |
| GET/POST | `/family-members`        | List / add family members                 |
| DELETE | `/family-members/{id}`    | Remove a family member (+ their holdings) |
| GET    | `/assets/search?q=...`    | Live ticker search                        |
| GET/POST | `/holdings`               | List / add holdings                       |
| PUT/DELETE | `/holdings/{id}`       | Edit / remove a holding                   |
| GET    | `/portfolio/summary`      | Total net worth + breakdowns              |

Full interactive docs at `/docs` once the backend is running.

## 6. Notes & next steps
- Prices come from an unauthenticated Yahoo Finance endpoint — fine for personal use, but consider a paid provider (Alpha Vantage, IEX, Polygon) for production reliability/rate limits; swap it in `app/market_data.py` only.
- Multi-currency assets are stored with their native currency but summed into a single `BASE_CURRENCY` total without FX conversion in this version — add an FX rate lookup in `valuation.py` if you hold non-USD assets.
- For schema migrations beyond the initial `create_all()`, wire in Alembic (not included) so future model changes don't require dropping tables.
