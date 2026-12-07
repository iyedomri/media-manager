# Project Structure

Proposed repository structure for the AI-Powered Social Media Manager.

The initial architecture keeps the system intentionally simple:

- **Next.js + TypeScript:** frontend only.
- **Python + FastAPI:** the single backend for application logic, AI, integrations, and video processing.
- **SQLite initially, PostgreSQL later:** persistent application data.
- **FFmpeg:** video editing and rendering.
- **Local disk storage initially:** uploaded and generated media, behind a replaceable storage interface.

The structure is modular so individual components can grow without splitting the application into multiple backend services too early.

## 1. Repository Layout

```text
ai-social-media-manager/
│
├── frontend/                       # Next.js + TypeScript application
│   ├── public/                     # Static assets
│   ├── src/
│   │   ├── app/                    # Pages, layouts, and routes
│   │   │   ├── (auth)/             # Login and registration pages
│   │   │   ├── dashboard/          # Main dashboard
│   │   │   ├── manager/            # AI manager chat, suggestions, footage requests
│   │   │   ├── media/              # Virtual media library
│   │   │   ├── editor/             # Video editor workspace
│   │   │   ├── analytics/          # Account and Reel analytics
│   │   │   ├── research/           # Trend and competitor research
│   │   │   └── settings/           # Account and application settings
│   │   │
│   │   ├── components/             # Reusable UI components
│   │   │   ├── layout/
│   │   │   ├── dashboard/
│   │   │   ├── manager/
│   │   │   ├── media/
│   │   │   ├── editor/
│   │   │   ├── jobs/               # Progress indicators and job status UI
│   │   │   └── analytics/
│   │   │
│   │   ├── features/               # Feature-specific frontend logic
│   │   │   ├── authentication/
│   │   │   ├── ai-manager/
│   │   │   ├── instagram/
│   │   │   ├── media-library/
│   │   │   ├── video-projects/
│   │   │   ├── jobs/
│   │   │   └── analytics/
│   │   │
│   │   ├── hooks/                  # Reusable React hooks
│   │   ├── lib/
│   │   │   └── api/                # API client (GENERATED from OpenAPI, do not hand-edit)
│   │   ├── types/                  # Frontend-only types (API types come from the generated client)
│   │   └── styles/                 # Global styles
│   │
│   ├── .env.example
│   ├── package.json
│   └── tsconfig.json
│
├── backend/                        # Single Python + FastAPI backend
│   ├── app/
│   │   ├── main.py                 # FastAPI application entry point
│   │   ├── core/                   # Configuration, security, logging
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── crypto.py           # Encryption helpers for stored tokens
│   │   │   └── logging.py
│   │   │
│   │   ├── api/                    # HTTP routes and request handling
│   │   │   ├── dependencies.py
│   │   │   └── routes/
│   │   │       ├── auth.py
│   │   │       ├── instagram.py
│   │   │       ├── media.py
│   │   │       ├── uploads.py      # Chunked/resumable upload endpoints
│   │   │       ├── jobs.py         # Job status and progress
│   │   │       ├── analysis.py
│   │   │       ├── editing.py
│   │   │       ├── manager.py      # AI manager messages and suggestions
│   │   │       ├── research.py
│   │   │       └── analytics.py
│   │   │
│   │   ├── models/                 # Database models
│   │   ├── schemas/                # Pydantic request/response schemas
│   │   ├── repositories/           # Database queries and persistence
│   │   │
│   │   ├── integrations/           # Replaceable external providers (interfaces + implementations)
│   │   │   ├── storage/            # StorageBackend interface; local.py now, S3-compatible later
│   │   │   ├── ai_providers/       # ModelProvider interface; local models and hosted LLM APIs
│   │   │   └── instagram_client/   # Thin wrapper around the Instagram/Meta API
│   │   │
│   │   ├── services/               # Application/business logic ("does the work")
│   │   │   ├── instagram/
│   │   │   ├── media_storage/
│   │   │   ├── video_analysis/
│   │   │   ├── video_editing/
│   │   │   ├── research/
│   │   │   ├── analytics/
│   │   │   ├── jobs/               # Job creation, status updates, retries
│   │   │   └── publishing/
│   │   │
│   │   ├── ai/                     # AI-specific modules ("makes the decisions")
│   │   │   ├── classification/
│   │   │   ├── scene_detection/
│   │   │   ├── recommendations/
│   │   │   ├── content_planning/
│   │   │   └── agents/             # Orchestration only: calls services and ai modules
│   │   │
│   │   ├── workers/                # Background task functions
│   │   └── utils/                  # Shared backend utilities
│   │
│   ├── tests/
│   │   ├── fixtures/               # Tiny sample clips for fast FFmpeg/analysis tests
│   │   ├── unit/
│   │   └── integration/
│   ├── migrations/                 # Database migrations (e.g. Alembic)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
│
├── storage/                        # Local dev media (GITIGNORED; location set by STORAGE_ROOT)
│   ├── uploads/                    # Original user-uploaded files
│   ├── processed/                  # Extracted frames and intermediate files
│   ├── exports/                    # Final rendered videos
│   └── thumbnails/                 # Generated preview images
│
├── docs/                           # Project documentation (the root README.md is the only README)
│   ├── STRUCTURE.md
│   ├── ARCHITECTURE.md
│   └── API.md
│
├── scripts/                        # Setup, development, and maintenance scripts
│   └── generate-api-client.sh      # Regenerates the TypeScript client from the OpenAPI schema
├── docker-compose.yml              # Optional at first; backend, frontend, later Postgres/Redis
├── .gitignore
└── README.md
```

## 2. Responsibilities

### Frontend — `frontend/`

The frontend is responsible for the user experience only.

It displays:
- Instagram account overview and available insights.
- Uploaded videos and their AI-generated classifications.
- Video projects, previews, and export status.
- Job progress, failures, and retry controls.
- Research findings and content suggestions.
- AI manager messages and requests for additional footage.
- Approval controls before publishing.

The frontend communicates with the FastAPI backend over HTTP APIs. It should not contain AI processing, database credentials, or direct Instagram API secrets.

### Backend — `backend/`

The backend is the central application layer. It handles:

| Module | Responsibility |
|---|---|
| `api/` | Receives and validates frontend requests |
| `core/` | Configuration, authentication, security, token encryption and logging |
| `models/` | Database entities |
| `schemas/` | Validates API input and output |
| `repositories/` | Reads and writes database records |
| `integrations/` | Interfaces and implementations for storage, AI model providers, and Instagram |
| `services/` | Implements application workflows |
| `ai/` | Classification, recommendations and AI-agent logic |
| `workers/` | Runs tasks that take longer than a normal request |

Keep business logic in services rather than placing it directly inside API route functions.

#### Dividing responsibility between `services/`, `ai/`, and `agents/`

These three areas can overlap if the boundaries are not explicit. Use this rule:

- **`services/` do the work.** They fetch data, run FFmpeg, call integrations, and persist results.
- **`ai/` modules make the decisions.** They classify, detect scenes, rank, and plan.
- **`ai/agents/` only orchestrate.** They call services and AI modules in a controlled sequence. They contain no domain logic of their own.

For example, research data is *collected* by `services/research/`, *interpreted* by `ai/recommendations/`, and the two are *sequenced* by an agent.

### Integrations — `backend/app/integrations/`

External dependencies sit behind interfaces so providers can be replaced without touching business logic.

The two most important interfaces:

- **`StorageBackend`:** `save`, `open`, `delete`, `get_url`. Local disk now; S3-compatible object storage later.
- **`ModelProvider`:** a common interface for vision/classification and LLM calls. Local pretrained models and hosted APIs can be swapped or combined. Because hosted APIs have usage limits or costs, log every call and enforce per-user and global usage caps, which matters on a $0 budget.

The Instagram client lives here too, so API changes or permission differences stay isolated from `services/instagram/`.

### AI modules — `backend/app/ai/`

The AI modules provide focused capabilities:

- **Classification:** assigns labels such as boxing, chest, back, footwork or conditioning.
- **Scene detection:** identifies useful moments and scene boundaries inside longer videos.
- **Recommendations:** suggests content based on available footage and performance data.
- **Content planning:** turns research and account goals into a proposed Reel plan.
- **Agents:** coordinates tools and workflows. Start with explicit Python functions and controlled workflows; add more autonomous behavior only when needed.

#### Frame-sampling strategy

Classifying every frame is too slow and unnecessary. Instead:

1. Sample frames at a fixed interval (for example, one every 1–2 seconds).
2. Add extra samples at detected scene boundaries.
3. Classify the sampled frames and aggregate results per segment.
4. Store frame references, labels, and confidence scores so analysis is never re-run unless the model or settings change.

### Video services — `backend/app/services/video_editing/`

This module orchestrates FFmpeg.

It should support:
- Trimming and combining clips.
- Resizing and formatting videos for Reels.
- Adding subtitles, text, and audio.
- Rendering final exports.
- Tracking processing status and errors through `processing_jobs`.

FFmpeg performs the media operations; Python decides and coordinates which operations to run. Invoke FFmpeg with a safely constructed argument list (not an interpolated shell command) to avoid command injection. Limit concurrent renders and enforce per-user storage/processing quotas so one upload or project cannot exhaust the machine.

Keep a few tiny sample clips in `backend/tests/fixtures/` so trimming, merging, and formatting logic can be tested in seconds rather than on real footage.

### Jobs and background processing

Analysis and rendering are the slowest operations in the system, and the frontend must be able to show what is happening.

- Every long-running task creates a row in `processing_jobs` (owning `user_id`, type, status, progress, error, related asset or project). Job endpoints must verify that the job belongs to the authenticated user.
- Workers update progress and status as they run; the frontend polls `GET /jobs/{id}` (or switches to server-sent events later).
- Failed jobs keep their error message and can be retried.
- Include reliability fields such as `attempt_count`, `max_attempts`, `created_at`, `started_at`, `completed_at`, `cancelled_at`, and an `idempotency_key`. The idempotency key helps prevent duplicate exports or publishing actions when a task is retried.
- **Task runner:** start with FastAPI `BackgroundTasks` only for the local prototype. It is not durable: jobs can be lost if the process stops. Move to ARQ or RQ with Redis when jobs must survive restarts or run in separate worker processes.
- **Scheduled and recurring jobs:** Instagram token refresh and periodic insights collection need a scheduler, which `BackgroundTasks` does not provide. Use APScheduler for the prototype, or ARQ/RQ scheduled jobs once Redis is in place. Record these runs in `processing_jobs` too.

### Uploads

Phone videos are large, and a plain form upload will fail or time out on big files.

- Support chunked or resumable uploads through `uploads.py`. An established protocol such as tus avoids designing your own chunking scheme.
- Enforce limits on file size, duration, and supported formats and codecs (for example MP4 and MOV with H.264/HEVC).
- Validate actual file content and metadata with FFprobe before accepting the file, not just the filename or extension, and record a checksum.
- Generate storage paths on the server; prevent path traversal and never trust user-supplied filesystem paths.
- Create an analysis job automatically once an upload completes.

### Storage — `storage/`

Keep original uploads separate from temporary processing files and final exports.

The database should store file metadata and paths, not the video binary itself. Do not commit user videos, generated exports, secrets, or large model files to Git.

The storage root is configured through `STORAGE_ROOT` and must be explicitly listed in `.gitignore`. For a local prototype it can sit inside the project folder or, preferably, on a separate drive or directory outside the repository. Because all file access goes through `StorageBackend`, it can later be replaced with object storage without redesigning the rest of the application. Provide a deletion path that removes both the original upload and its derived files (thumbnails, extracted frames, intermediate files, and exports) when the user requests full media deletion.

**Retention:** intermediate files in `processed/` (extracted frames, temporary renders) grow quickly. Define a retention rule, for example delete them after analysis results are stored or after N days, and keep only what the app needs (thumbnails, stored analysis results, final exports). Failed or abandoned uploads (incomplete chunks) should be cleaned up automatically.

### API contract and shared types

FastAPI generates an OpenAPI schema automatically. Use it as the single source of truth:

- `scripts/generate-api-client.sh` runs a generator such as `openapi-typescript` against the backend schema.
- The output goes to `frontend/src/lib/api/` and is never edited by hand.
- Use **`openapi-typescript` + `openapi-fetch`**: the first generates TypeScript types from FastAPI's OpenAPI schema; the second provides a lightweight typed fetch client. `openapi-typescript` alone does not generate a complete API client.
- Regenerate the client whenever backend schemas change, and consider checking this in CI.

This prevents the frontend and backend from drifting apart, which is the main cost of a split architecture.

### Credentials and tokens

- Keep secrets (API keys, app secrets, encryption keys) in environment variables, never in source code or Git.
- Encrypt Instagram access tokens before storing them in `social_accounts` (see `core/crypto.py`), so a leaked database does not expose live credentials.
- Never return access tokens or app secrets to the frontend or include them in logs.
- Store only what is needed, and support disconnecting an account and deleting its tokens.
- Instagram long-lived tokens expire (roughly 60 days) and must be refreshed. Track expiry and status in `social_accounts`, refresh them with a scheduled job, and show a clear "reconnect your account" prompt when a token is expired or revoked. Verify exact token behavior against Meta's current documentation.
- Restrict CORS to the frontend origin, and rate-limit authentication, upload, and publishing endpoints.
- Support full account deletion: removing a user must delete their tokens, media, derived files, and database records.

## 3. Initial Database Entities

Start with a small data model. Add fields and tables as actual workflows require them.

| Entity | Purpose |
|---|---|
| `users` | User accounts |
| `social_accounts` | Connected Instagram accounts and encrypted token references, with token expiry, last refresh time, and connection status (active, expired, revoked); owned by a user |
| `media_assets` | Uploaded source videos and media metadata; owned by a user |
| `media_segments` | AI-detected scenes and candidate moments inside longer videos, including timestamps, confidence score, model/version, analysis date, and review state |
| `media_tags` | AI-generated or user-defined classifications |
| `media_asset_tags` | Many-to-many relationship between whole media assets and tags |
| `media_segment_tags` | Many-to-many relationship between detected segments and tags, with optional confidence values |
| `audio_assets` | Music and audio tracks, including source and licensing information; owned by a user, or marked as part of a shared library |
| `processing_jobs` | Background job type, status, progress, errors, retry counters/timestamps, idempotency key, and related asset or project; carries `user_id` directly |
| `video_projects` | Reel editing projects; owned by a user |
| `video_clips` | Segments the user or AI chose for a project, with timestamps |
| `render_outputs` | Each export version of a project, so re-renders are tracked |
| `published_posts` | Posts published or scheduled through supported integrations; owned by a user |
| `post_insights` | Available performance metrics collected over time |
| `content_ideas` | Research findings and proposed content; owned by a user |
| `manager_messages` | AI manager suggestions, footage requests, and user replies; owned by a user |
| `ai_feedback` | User corrections and feedback on AI decisions; owned by a user |

Note the distinction between `media_segments` and `video_clips`: segments are what the AI *detected* as possibly useful; clips are what was actually *selected* for a specific project. Keep tags for whole assets separate from tags for individual segments. Store the model/version, confidence, analysis timestamp, and whether a user has confirmed or corrected each AI classification.

Use SQLite for the first local prototype if it makes setup faster. Use PostgreSQL when you need concurrent users, stronger deployment options, or more advanced database features. SQLAlchemy can help keep database access portable. If you use SQLite with background workers, enable WAL mode to reduce "database is locked" errors, and move to PostgreSQL once you run a separate worker process.

**Ownership and authorization:** user-owned records must carry a `user_id` directly or through a clearly enforced parent relationship. Enforce ownership checks in backend services/API dependencies for every read, update, delete, upload, export, and publish operation. Hiding another user's data in the frontend is not security. `processing_jobs` and other directly accessed records carry `user_id`; child records such as `video_clips`, `render_outputs`, and `post_insights` may inherit ownership through their parent (`video_projects`, `published_posts`), but every query must still check it.

## 4. Main Data Flow

```text
                  FRONTEND
                     |
                     | HTTP API (generated TypeScript client)
                     v
              FASTAPI BACKEND  <------> PROCESSING JOBS / WORKERS
                     |
          +----------+-----------+
          |          |           |
          v          v           v
      INSTAGRAM    MEDIA       AI ENGINE
      INTEGRATION  STORAGE        |
          |          |            |
          v          v            v
       INSIGHTS   RAW VIDEO   CLASSIFICATION
          |          |        & ANALYSIS
          |          |            |
          +----------+------------+
                     |
                     v
              CONTENT PLANNING <----> AI MANAGER (suggestions,
                     |                 footage requests)
                     v
               VIDEO EDITING
                  (FFmpeg)
                     |
                     v
                VIDEO EXPORT
                     |
                     v
              USER APPROVAL
                     |
                     v
          INSTAGRAM PUBLISHING
                     |
                     v
              PERFORMANCE DATA
                     |
                     +----> AI FEEDBACK
```

## 5. Build Order

Do not implement every folder or module at once. Build one complete workflow at a time.

### Parallel track — Instagram developer setup (start now)

Instagram access has external approval timelines you do not control, so begin early and work on it alongside Phases 1–4:

- Convert the Instagram account to a Business or Creator account.
- Create a Meta developer app and configure the required products and permissions.
- Identify which permissions need app review (especially for publishing) and submit early.
- Use a test account and test users while review is pending.
- Prepare what Meta app review typically requires: a public privacy policy URL, a data deletion mechanism or callback, and a clear explanation of how each permission is used. Check the current requirements in Meta's documentation.

### Phase 1 — Foundation
- Create the repository, `.gitignore` (including `storage/`), and `.env.example` files.
- Set up Next.js and FastAPI.
- Connect the frontend to the backend using the generated API client.
- Add basic configuration and health-check endpoints.
- Add basic authentication (register and login, password hashing, session or token handling) and the `users` table, so ownership checks apply from the first upload endpoint onward.
- Add the `processing_jobs` table and a minimal job status endpoint.

### Phase 2 — Media Library
- Upload a video with size and format limits, using chunked or resumable upload.
- Save it through the `StorageBackend` interface.
- Store its metadata in the database.
- Display it in the frontend.
- Support deletion and basic organization.

### Phase 3 — Video Analysis and AI Manager (first version)
- Extract video metadata.
- Extract frames using the sampling strategy and generate thumbnails.
- Run analysis as background jobs with visible progress.
- Detect segments and add basic AI classification.
- Allow users to correct classifications.
- Add a minimal AI manager stub that reports on the library and requests missing footage, for example: "I found 12 boxing clips, but none with a slow-motion shot. Want to record one?"

### Phase 4 — Video Creation
- Create a video project.
- Select clips and timestamps.
- Use FFmpeg to trim and combine clips.
- Export a vertical video and record it in `render_outputs`.
- Preview and approve the result.

### Phase 5 — Instagram Integration
- Connect supported professional Instagram accounts, with encrypted token storage.
- Retrieve available account and post insights.
- Implement publishing where permissions allow.
- Store performance snapshots.
- Add scheduled jobs for token refresh and periodic insights collection.
- Handle expired or revoked connections with a reconnect flow.
- Make publishing idempotent so a retried job never posts the same Reel twice.

### Phase 6 — Research and Learning
- Add trend and content research sources.
- Compare research findings with the user's own performance.
- Generate content recommendations and expand the AI manager.
- Track user feedback and outcomes.
- Improve recommendations using accumulated evidence.

## 6. Architecture Rules

1. **One backend initially:** do not create a second backend service until there is a measurable reason.
2. **Separate responsibilities:** API routes, business logic, AI logic, and database access should remain distinct. Services do the work, `ai/` makes decisions, agents only orchestrate.
3. **Use background processing:** video analysis and rendering should not block normal API requests, and every such task is tracked in `processing_jobs`.
4. **Keep original media:** never modify or overwrite the user's source video during editing. Originals are removed only by explicit user deletion, which also removes derived files.
5. **Make AI decisions inspectable:** save classifications, selected timestamps, and editing instructions.
6. **Require approval initially:** do not automatically publish content until the workflow is reliable and the user explicitly enables it.
7. **Protect credentials:** keep secrets in environment variables, encrypt stored tokens, and never put either in source code or Git.
8. **Design for replacement:** use clear interfaces (`StorageBackend`, `ModelProvider`, Instagram client) so providers can change later.
9. **One source of truth for the API:** generate the frontend client from the FastAPI OpenAPI schema rather than writing types by hand.
10. **Avoid premature complexity:** begin with local storage, a simple task runner, and SQLite if appropriate. Add Redis, PostgreSQL, Docker Compose services, and cloud infrastructure when the project actually needs them.
11. **Enforce ownership on the backend:** every user-owned resource must be checked against the authenticated user for every operation.
12. **Make media processing safe:** validate content, constrain resource usage, avoid shell interpolation, and prevent unsafe filesystem access.
13. **Make retries safe:** use job attempt limits and idempotency keys for operations that must not run twice.

## 7. Development Environment

- **Docker Compose** is optional at first, but becomes valuable once you add PostgreSQL or Redis, and it keeps FFmpeg versions consistent across machines.
- **Tests:** unit-test classification, planning, and FFmpeg command construction; use the small fixtures in `backend/tests/fixtures/` for integration tests of trimming and rendering. Add authorization tests that confirm one user cannot read, modify, or delete another user's media, jobs, projects, or posts.
- **CI (later):** run backend tests, lint, and verify the generated API client is up to date.
- **Backups:** even for a local prototype, back up the database and `STORAGE_ROOT` regularly. Raw footage is the user's most valuable data and is not recoverable if lost.

## 8. Important Scope Notes

- Instagram API access depends on account type, permissions, review requirements, and supported endpoints.
- Researching public competitor content may require separate permitted data sources; do not assume Instagram's official API exposes arbitrary competitor Reel insights.
- Music selection must respect licensing and platform availability; store licensing information with each audio asset.
- AI classifications are suggestions and should remain editable.
- Performance metrics show associations, not guaranteed causes of reach or engagement.

---

**Architecture principle:** Start as one modular application. Prove the upload → classify → edit → export workflow locally. Expand into Instagram integration, research, publishing, and continuous learning only after the foundation works.
