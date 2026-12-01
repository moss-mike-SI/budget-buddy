# Budget Buddy

[![CI/CD](https://github.com/moss-mike-SI/budget-buddy/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/moss-mike-SI/budget-buddy/actions/workflows/ci-cd.yml)

Budget Buddy is a personal expense and budget tracking web app. Users create an account, record income and expenses in five categories (food, housing, transportation, entertainment, utilities), set monthly budgets, and see a monthly dashboard that flags any category that has gone over budget.

**Team:** Mike Moss, Advitya Sawhney

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite, React Router |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2 |
| Database | PostgreSQL 16 |
| Auth | bcrypt password hashing, JWT bearer tokens (expire after 30 idle minutes, revoked on logout) |
| Testing | Pytest (unit, API/integration, system), Vitest + Testing Library |
| Static analysis | Ruff (backend, incl. Bandit security rules), ESLint (frontend) |
| CI/CD | GitHub Actions → Docker images on GitHub Container Registry → Render |

## Repository layout

```
backend/            FastAPI app (app/), pytest suite (tests/), SQL schema + sample data (db/)
frontend/           React app (src/), Vitest tests (*.test.js[x]), nginx config
docs/               Scope changes, testing notes and captured test evidence
.github/workflows/  CI/CD pipeline
docker-compose.yml  Full local stack: Postgres + API + web
render.yaml         Hosting blueprint for Render
```

## Running locally

### Option A: Docker (whole stack, one command)

Requires Docker Desktop.

```bash
docker compose up --build
```

Then open http://localhost:8080. The API runs at http://localhost:8000 (interactive docs at http://localhost:8000/docs).

Stop it with `docker compose down`, or `docker compose down -v` to also delete the database.

### Option B: Run each part yourself (for development)

Prerequisites: Python 3.12+, Node 20+, and a PostgreSQL 16 database. For a database you can run `docker compose up db`.

**Backend**

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env          # then edit BB_DATABASE_URL / BB_SECRET_KEY
uvicorn app.main:app --reload # http://localhost:8000/docs
```

If you skip the `.env` file, the backend falls back to a local SQLite file, which is fine for a quick try.

**Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173 (proxies /api to :8000)
```

### Database scripts and sample data

The API creates its tables automatically on startup. The SQL scripts are there so you can build the database by hand or review the data model:

| File | What it does |
|---|---|
| `backend/db/schema.sql` | Creates the enum types, tables, constraints and indexes (PostgreSQL 16) |
| `backend/db/sample_data.sql` | Loads a demo account with 3 months of transactions and budgets |
| `backend/app/seed.py` | Same sample data, loaded through the app's models (works on PostgreSQL or SQLite) |

**Demo login:** `demo@budgetbuddy.app` / `Demo1234`. September 2026 is within budget, October 2026 is over the entertainment budget, and November 2026 is over the food budget.

Load the sample data in one of these ways:

```bash
# Docker stack running:
docker compose exec backend python -m app.seed

# Local backend (from backend/, with BB_DATABASE_URL set):
python -m app.seed            # add --reset to recreate the demo account

# Plain SQL:
psql "postgresql://budget:budget@localhost:5432/budget_buddy" -f backend/db/schema.sql
psql "postgresql://budget:budget@localhost:5432/budget_buddy" -f backend/db/sample_data.sql
```

CI loads both SQL files into a fresh PostgreSQL database on every run to make sure they stay valid.

### Configuration

All backend settings are environment variables with the `BB_` prefix:

| Variable | Default | Purpose |
|---|---|---|
| `BB_DATABASE_URL` | `sqlite:///./budget_buddy.db` | SQLAlchemy URL. `postgres://` URLs from hosting providers are accepted. |
| `BB_SECRET_KEY` | `change-me-in-production` | JWT signing key. **Must** be set in production. |
| `BB_ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Session lifetime |
| `BB_CORS_ORIGINS` | `http://localhost:5173,http://localhost:8080` | Allowed frontend origins |

The frontend image takes `API_UPSTREAM`, the URL nginx forwards `/api` requests to.

## Testing and static analysis

**Backend**

```bash
cd backend
ruff check .                 # lint + bug + security checks
ruff format --check .        # formatting
pytest --cov                 # 68 tests, coverage must be >= 85%
```

By default the tests use an in-memory SQLite database. To run them against PostgreSQL the way CI does:

```bash
BB_TEST_DATABASE_URL=postgresql+psycopg://budget:budget@localhost:5432/budget_test pytest
```

**Frontend**

```bash
cd frontend
npm run lint                 # ESLint, zero warnings allowed
npm test                     # Vitest
npm run coverage             # Vitest with a coverage report
```

The test levels are:

- **Unit:** `backend/tests/test_budget_service.py` and `test_seed.py` covers the budgeting math, Decimal precision and month boundaries. `frontend/src/utils/money.test.js` covers the frontend helpers.
- **API / integration:** `test_auth.py`, `test_transactions.py` and `test_budgets_dashboard.py` call the real FastAPI app and database through HTTP.
- **Component:** the frontend `*.test.jsx` files render React components and simulate a user.
- **System:** `test_system_workflow.py` walks through register → budget → transactions → dashboard → edit/delete → logout. The CI `docker-smoke-test` job runs the built containers end to end.

Captured output from these runs is in [`docs/evidence/`](docs/evidence/), and [`docs/TESTING.md`](docs/TESTING.md) maps tests to requirements.

## CI/CD pipeline

`.github/workflows/ci-cd.yml` runs on every pull request and on every push to `main`:

```
PR / push
  ├─ Backend · Ruff static analysis
  ├─ Backend · Pytest against a PostgreSQL service      ─┐
  ├─ Frontend · ESLint → Vitest (+coverage) → vite build ─┼─► Docker images + end-to-end smoke test
                                                          │
push to main / v* tag ─────────────────────────────────────┴─► Publish images to ghcr.io
                                                               ├─ main: Deploy (Render deploy hooks)
                                                               └─ v* tag: GitHub Release with artifacts
```

Each run uploads its test reports (JUnit XML, coverage) and the production frontend build (`frontend-dist`) as workflow artifacts.

## Deployment

### Deployable artifacts

- Docker images, pushed by CI on every merge to `main`:
  - `ghcr.io/moss-mike-si/budget-buddy-backend:latest` (also tagged `sha-<commit>` and the version)
  - `ghcr.io/moss-mike-si/budget-buddy-frontend:latest`
- A GitHub Release, created for any `v*` tag. It contains the built frontend, the backend source bundle and `docker-compose.yml`:

  ```bash
  git tag v1.0.0
  git push origin v1.0.0
  ```

### Hosting on Render (HTTPS included)

1. In Render, go to **New → Blueprint**, pick this repository, and Render reads `render.yaml`. That creates the Postgres database, the API service and the web service.
2. Once both services are up, set `BB_CORS_ORIGINS` on the API to the web service's URL, and `API_UPSTREAM` on the web service to the API's URL.
3. For each service, copy its **Deploy Hook** URL (Settings → Deploy Hook). Add them as GitHub repository secrets named `RENDER_BACKEND_DEPLOY_HOOK` and `RENDER_FRONTEND_DEPLOY_HOOK`.
4. From then on, every merge to `main` that passes CI redeploys automatically. Until the secrets are set, the deploy job skips the hosted deploy and says so in the log.

You can also run the published images on any Docker host with `docker compose`, setting `BACKEND_IMAGE` and `FRONTEND_IMAGE` to the GHCR image names.

## Team workflow

- `main` is protected. Work happens on feature branches and is merged by pull request after CI passes and the other team member approves (NF6).
- Features, tasks and bugs are tracked as GitHub Issues and linked from PRs (`Closes #N`).
- The PR template asks for the requirement IDs covered and how the change was tested.

## Requirements traceability

See [`docs/TESTING.md`](docs/TESTING.md) for the mapping from F1–F14 / NF1–NF7 and UC-001–UC-009 to code and tests. [`docs/CHANGES.md`](docs/CHANGES.md) records how the implementation differs from the Phase II plan.
