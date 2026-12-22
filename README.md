# Gas Depot Locator (Group 03, IUC BTECH CSE 3)

REST API to find nearby depots offering the cooking-gas brand or cylinder size you need.

**Stack:** FastAPI, PostgreSQL, React + Vite.
**You need:** Python 3.11+, PostgreSQL, Git, and Node.js 22+ for the web page.

## Install (Windows PowerShell)

1. Create the database. Open **SQL Shell (psql)** or the pgAdmin Query Tool as `postgres` and run these one at a time:
   ```sql
   CREATE USER gas WITH PASSWORD 'local_development_only';
   CREATE DATABASE gas_depot OWNER gas;
   ```
2. Prepare Python:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   cd backend
   pip install -r requirements-dev.txt
   ```
   If PowerShell refuses to activate, first run `Set-ExecutionPolicy -Scope Process RemoteSigned`.
3. Create your settings file: `copy .env.example .env`. In `DATABASE_URL`, use the port of your own PostgreSQL (5432 is the usual one).
4. Generate a secret and paste it after `JWT_SECRET=` in `.env`:
   `python -c "import secrets; print(secrets.token_hex(32))"`
5. Create the tables: `python -m app.setup_db`
6. Start the API: `uvicorn app.main:app --reload`
7. Open http://localhost:8000/docs

Never commit `.env`.

## Useful commands (from `backend`)

- Run the tests: `python -m pytest -q`
- Make a registered account admin: `python -m app.create_admin admin@example.com`

## When a file in `db/` changes

- A new file was added: `python -m app.setup_db`
- An existing table changed: `python -m app.setup_db --reset`. **This deletes all local data.**

Docker is optional: `docker compose up -d db` starts the same database on port 5433 and creates the tables.

## Web page

`cd frontend`, `copy .env.example .env`, `npm install`, `npm run dev`, then open http://localhost:5173.

Endpoints are listed in `docs/api-contract.md`.
