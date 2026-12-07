# Design — Application Foundation (Milestone 1)

Design document for the first build step in [plan.md](plan.md) (*1. Application foundation*). It translates [STRUCTURE.md](STRUCTURE.md) into concrete decisions for this milestone only. Later milestones (media library, analysis, reels, Instagram) get their own design sections when their step starts.

## 1. Goal and exit check

Deliver a runnable Next.js frontend + single FastAPI backend where a user can register, log in, and read their own job records — with everything else (uploads, analysis, rendering) still out of scope.

**Exit check (from plan.md):** start both apps from the documented instructions; verify login, health, and that one user cannot read another user's job.

## 2. Technology decisions

| Concern | Choice | Rationale |
|---|---|---|
| Frontend | Next.js (App Router) + TypeScript | Required by STRUCTURE.md; generated API client fits naturally under `src/lib/api/` |
| Backend | Python 3.11+ + FastAPI + Uvicorn | Single backend for all future logic; OpenAPI schema is free |
| Database | SQLite (WAL mode) + SQLAlchemy 2.x + Alembic | Fastest local setup; migrations from day one so PostgreSQL later is a config change |
| Password hashing | `bcrypt` | Battle-tested, simple `hash` / `verify` API in `core/security.py` |
| Auth tokens | JWT (PyJWT), HS256, bearer header | Stateless, easy to enforce in a FastAPI dependency; no session store needed yet |
| API client | `openapi-typescript` + `openapi-fetch` | Single source of truth = FastAPI's OpenAPI schema; client is generated, never hand-edited |
| Background tasks | FastAPI `BackgroundTasks` | Prototype only — documented as non-durable; jobs are persisted in `processing_jobs` so status survives, but in-flight execution does not |
| Config | `pydantic-settings` + `.env` | One `core/config.py`, typed settings, `.env.example` committed |

Deliberately **not** used in this milestone: Redis, PostgreSQL, Docker Compose, refresh tokens, OAuth. They arrive when a milestone needs them (plan.md rules 10 and 7).

## 3. Repository layout (milestone 1 subset)

Only what this step creates; later milestones fill in the remaining STRUCTURE.md folders.

```text
media-manager/
├── frontend/                      # Next.js + TypeScript
│   ├── src/
│   │   ├── app/
│   │   │   ├── (auth)/            # /login, /register
│   │   │   ├── dashboard/         # landing page after login (placeholder)
│   │   │   └── layout.tsx, page.tsx
│   │   ├── lib/api/               # GENERATED client — do not hand-edit
│   │   │   ├── schema.d.ts        # types from openapi-typescript
│   │   │   └── client.ts          # openapi-fetch setup + auth header helper
│   │   ├── features/authentication/  # login/register forms, token handling
│   │   └── components/layout/
│   ├── .env.example               # NEXT_PUBLIC_API_URL
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── main.py                # app factory, CORS, router registration
│   │   ├── core/
│   │   │   ├── config.py          # pydantic-settings
│   │   │   └── security.py        # bcrypt + JWT helpers
│   │   ├── api/
│   │   │   ├── dependencies.py    # get_current_user
│   │   │   └── routes/
│   │   │       ├── auth.py        # register, login, me
│   │   │       ├── health.py      # liveness + db check
│   │   │       └── jobs.py        # job status (ownership-enforced)
│   │   ├── models/                # SQLAlchemy models: users, processing_jobs
│   │   ├── schemas/               # Pydantic request/response models
│   │   ├── repositories/          # queries (users, jobs)
│   │   └── services/              # auth service (hashing, token issue)
│   ├── tests/
│   │   ├── unit/
│   │   └── integration/           # register/login/health/isolation tests
│   ├── migrations/                # Alembic
│   ├── requirements.txt
│   └── .env.example               # DATABASE_URL, JWT_SECRET, CORS_ORIGINS, ...
│
├── scripts/
│   └── generate-api-client.sh     # OpenAPI schema → frontend/src/lib/api/
├── storage/                       # GITIGNORED (STORAGE_ROOT) — empty in milestone 1
├── .gitignore                     # storage/, .env, __pycache__, node_modules, *.db
├── DESIGN.md                      # this file
├── STRUCTURE.md
├── plan.md
├── PROGRESS.md
└── README.md
```

## 4. Backend design

### Application entry — `app/main.py`
- Create the FastAPI app with title/version so `/docs` and `/openapi.json` are useful.
- CORS: allow only the configured frontend origin(s) (`CORS_ORIGINS`), credentials off (bearer tokens are used instead of cookies).
- Register routers under `/api/...`.
- On startup: ensure `STORAGE_ROOT` exists (harmless now, required from milestone 2) and check DB connectivity.

### Layering rule (STRUCTURE.md rule 2)
Routes validate and delegate; `services/` do the work; `repositories/` own queries; routes never write SQL directly. `get_current_user` in `api/dependencies.py` is the single authentication choke point — every protected route depends on it.

### Configuration — `core/config.py`
| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy URL | `sqlite:///./app.db` |
| `JWT_SECRET` | HS256 signing key | required, no default in prod |
| `JWT_EXPIRES_MIN` | access-token lifetime | `60` |
| `CORS_ORIGINS` | allowed origins, comma-separated | `http://localhost:3000` |
| `STORAGE_ROOT` | media root (used from milestone 2) | `./storage` |
| `MAX_UPLOAD_BYTES` | reserved for milestone 2 | — |

### Health — `GET /api/health`
Returns `{ "status": "ok", "database": "ok", "version": "..." }`; 503 if the DB check fails. Used by both local smoke tests and later monitoring.

## 5. Authentication design

- **Register** `POST /api/auth/register` — email + password; password (min 8 chars) hashed with bcrypt; unique email → 409 on conflict. Response: created user (no hash), or 201.
- **Login** `POST /api/auth/login` — verifies hash, returns `{ access_token, token_type: "bearer", user }`.
- **Me** `GET /api/auth/me` — returns the authenticated user; 401 without/with invalid token.
- Token payload: `sub` (user id), `exp`; verified in `get_current_user`, which loads the user and raises 401 on missing/expired/unknown user.
- **Storage on the frontend:** bearer token in `localStorage` for the prototype (simplest with the generated fetch client). Documented tradeoff: later switch to an httpOnly cookie if CSRF/exposure concerns grow — no backend change required for the milestone-1 exit check.
- No refresh tokens, password reset, or email verification in this milestone.

## 6. Database schema (milestone 1)

```sql
users (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  email         TEXT NOT NULL UNIQUE,   -- case-insensitivity enforced app-side (repo lookup uses LOWER())
  password_hash TEXT NOT NULL,
  created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

processing_jobs (
  id              TEXT PRIMARY KEY,            -- UUID
  user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  type            TEXT NOT NULL,               -- e.g. 'analysis', 'render' (milestone 2+)
  status          TEXT NOT NULL DEFAULT 'queued',  -- queued|running|succeeded|failed|cancelled
  progress        REAL NOT NULL DEFAULT 0,     -- 0..100
  error           TEXT,                        -- set when status='failed'
  attempt_count   INTEGER NOT NULL DEFAULT 0,
  max_attempts    INTEGER NOT NULL DEFAULT 3,
  idempotency_key TEXT,
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  started_at      TIMESTAMP,
  completed_at    TIMESTAMP,
  cancelled_at    TIMESTAMP,
  updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_processing_jobs_user ON processing_jobs(user_id, created_at);
CREATE UNIQUE INDEX ux_processing_jobs_idem ON processing_jobs(user_id, idempotency_key)
  WHERE idempotency_key IS NOT NULL;
```

- Alembic owns the schema: one initial migration; no `create_all` outside tests.
- SQLite connects with `PRAGMA journal_mode=WAL` and `PRAGMA foreign_keys=ON`.
- The job table is created now (plan.md milestone 1) even though only milestone 2+ enqueues real work; milestone 1 seeds test jobs through the API/tests so the exit check can verify isolation.

## 7. API surface (milestone 1)

| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/api/health` | no | liveness + DB check |
| POST | `/api/auth/register` | no | 201 / 409 |
| POST | `/api/auth/login` | no | 401 on bad credentials |
| GET | `/api/auth/me` | bearer | current user |
| GET | `/api/jobs/{id}` | bearer | **owner only** |
| GET | `/api/jobs` | bearer | list current user's jobs (paginated, `limit`/`offset`) |

**Ownership rule:** every `processing_jobs` query filters by `user_id` from the token. A job that exists but belongs to another user returns **404** (not 403) so job IDs are not confirmed to exist across accounts. Same rule will apply to every user-owned entity from milestone 2 onward.

## 8. Frontend design

- **Pages:** `(auth)/login`, `(auth)/register`, `dashboard` (protected placeholder showing `/api/auth/me` + job list), root `/` redirects to `/dashboard` or `/login`.
- **API access:** `frontend/src/lib/api/` is generated — `schema.d.ts` (types) + `client.ts` (openapi-fetch instance with an `Authorization: Bearer` header injected from the stored token). Feature code calls `api GET/POST ...`, never `fetch` by hand.
- **Auth feature module:** `features/authentication/` owns the token (read/write/clear), a `useAuth` hook, and route protection (redirect to `/login` when no valid token; call `/api/auth/me` to validate).
- **Styling:** minimal global CSS for now; design system comes with the dashboard milestone.

## 9. Generated API client pipeline

`scripts/generate-api-client.sh`:

1. `curl` the backend's `/openapi.json` (backend must be running).
2. `npx openapi-typescript schema.json -o frontend/src/lib/api/schema.d.ts`.
3. Commit the output; CI (milestone 7) will diff it to catch drift.

Regenerate whenever backend schemas change. Hand-editing `frontend/src/lib/api/` is forbidden (STRUCTURE.md).

## 10. Local setup (to be documented in README during implementation)

```bash
# backend
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# frontend
cd frontend && npm install
npm run dev          # http://localhost:3000, proxies/points to NEXT_PUBLIC_API_URL

# regenerate API client after backend changes
./scripts/generate-api-client.sh
```

## 11. Testing plan for the exit check

- **Integration:** register → login → `/api/auth/me`; health returns 200; bad password → 401; duplicate email → 409.
- **Ownership (the critical one):** user A creates a job, user B requests it → 404; A requests it → 200. Also: no token → 401.
- **Manual smoke test** from the documented instructions reproduces the same flow in the browser.

## 12. Out of scope for this step

Uploads, `StorageBackend` implementation, FFprobe validation, analysis jobs, rendering, Instagram, rate limiting, refresh tokens. `processing_jobs.type` values beyond the test seed are introduced by milestone 2.
