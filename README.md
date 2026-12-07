# AI-Powered Social Media Manager

## 1. Overview

An AI-powered web platform that manages and optimizes social media content creation and publishing.

The system connects Instagram analytics, content research, AI-powered media analysis, virtual media storage, and video editing tools into one integrated workflow.

Its main objective is to help content creators grow their social media accounts by researching successful content, understanding their own media resources, producing optimized videos, publishing them, and learning from their performance.

The system doesn't just edit videos. It acts as an intelligent social media manager that continuously improves its content strategy.

## 2. Core Architecture

The platform consists of five main components:

### A. Instagram Integration

Connects to the user's Instagram account and retrieves available account insights.

Data includes:
- Published Reels.
- Views and reach.
- Likes, comments, shares and saves.
- Follower growth.
- Captions and hashtags.
- Individual content performance.

### B. AI Brain / Manager

The central intelligence responsible for coordinating the entire platform.

Responsibilities:
- Analyze Instagram performance.
- Research trends and successful content.
- Identify patterns in high-performing videos.
- Generate content ideas.
- Select appropriate footage from storage.
- Communicate with the editing tool.
- Evaluate published content.
- Learn from previous results.
- Request additional footage when necessary.

### C. Research Tool

Researches successful content within the user's niche.

It analyzes:
- Most-viewed and most-engaging Reels.
- Popular content formats.
- Video structures and editing styles.
- Hooks and opening techniques.
- Music and audio trends.
- Hashtags and topics.
- Relevant content trends.

The objective is to understand what makes content successful and adapt those findings to the user's identity and resources, rather than simply copying other creators.

### D. Virtual Media Storage

A centralized space where users upload their raw videos and other media resources.

The AI automatically analyzes and classifies the uploaded footage.

Example classifications:

| Footage | Classification |
|---|---|
| Throwing punches | Boxing |
| Fast combinations | Punch speed |
| Moving around the ring | Footwork |
| Heavy bag training | Power training |
| Bench press | Chest |
| Pull-ups | Back |
| Sprinting | Conditioning |

Videos can have multiple classifications, and the AI can identify useful moments within longer recordings.

This storage becomes the platform's personal media library.

### E. Video Editing Tool

Receives instructions from the AI and transforms selected footage into finished content.

Possible operations:
- Cutting and arranging clips.
- Adding transitions.
- Adding captions and subtitles.
- Selecting music.
- Applying effects.
- Adjusting video speed.
- Creating hooks and introductions.
- Generating covers.
- Exporting videos in platform-compatible formats.

The editing process follows the AI's content strategy and the user's preferences.

## 3. Workflow

The complete workflow:

1. **Connect:** The user connects their Instagram account.
2. **Analyze:** The AI examines available account insights.
3. **Research:** The research tool discovers relevant trends and successful content.
4. **Store:** The user uploads raw footage into virtual storage.
5. **Classify:** AI analyzes and categorizes the footage.
6. **Plan:** The AI develops content ideas based on research and available resources.
7. **Create:** The AI selects footage and instructs the editing tool.
8. **Review:** The generated video can be reviewed and approved by the user.
9. **Publish:** The system publishes or schedules the content through supported Instagram integrations.
10. **Learn:** The AI monitors performance and uses the results to improve future decisions.

## 4. Continuous Learning System

One of the most important features is the feedback loop.

The AI evaluates the performance of its published content and compares results against previous content and relevant benchmarks.

For example:
- A Reel receives unusually high reach.
- The AI analyzes its opening, duration, structure, topic and engagement.
- It identifies potentially successful elements.
- It uses those findings when planning future videos.

If a video performs poorly, the AI investigates possible reasons and adjusts its strategy.

The goal is to develop an increasingly accurate understanding of what works for each individual account.

## 5. Interactive AI Manager

The AI should not operate entirely independently.

It can communicate with the user and request additional resources.

Example:

"You have several chest workout videos, but none contain a close-up angle showing the exercise technique. Record a short clip from a 45-degree angle so I can complete the planned Reel."

The user can also:
- Request specific content.
- Reject or modify suggestions.
- Set content preferences.
- Approve videos before publishing.
- Give feedback on editing decisions.

## 6. Main Objective

Build an intelligent platform that transforms raw media into optimized social media content through an automated, continuously improving workflow.

**The ultimate vision:**

A creator provides their media resources and connects their social media account. The AI handles research, content planning, media selection, editing, publishing and performance analysis.

Instead of manually managing every stage of content production, the creator works with an AI manager that understands their account, their resources and their objectives.

## 7. Important Considerations

- Instagram API permissions determine which analytics and publishing operations are available.
- Competitor research may require additional data sources.
- Music availability and licensing must be respected.
- AI-generated classifications should be editable by users.
- Publishing should include user approval and permission controls.
- Performance analysis must distinguish correlation from actual causes of success.

## 8. Local Development (Milestone 1)

Architecture and design details live in [STRUCTURE.md](STRUCTURE.md) and [DESIGN.md](DESIGN.md).

### Prerequisites

- **Node.js 20+** (frontend)
- **Python 3.11+** (backend)
- FFmpeg/FFprobe are **not** required until milestone 2.

### Backend (FastAPI + SQLite)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then edit values for your machine
alembic upgrade head               # creates app.db (SQLite, WAL mode)
uvicorn app.main:app --reload --port 8000
```

The API is served at `http://localhost:8000` (interactive docs at `/docs`, schema at `/openapi.json`).

**Environment variables** (`backend/.env`):

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./app.db` |
| `JWT_SECRET` | HMAC key for access tokens — **must** be a long random string outside local dev | dev-only default |
| `JWT_EXPIRES_MIN` | Access-token lifetime in minutes | `60` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:3000` |
| `STORAGE_ROOT` | Media storage root (used from milestone 2) | `../storage` |

### Frontend (Next.js)

```bash
cd frontend
npm install
cp .env.example .env.local         # usually nothing to change
npm run dev                        # http://localhost:3000
```

The browser only talks to the frontend origin: `next.config.ts` rewrites `/api/*` to the backend (`http://127.0.0.1:8000`), so no backend URL is hardcoded in browser code.

### Generated API client

The TypeScript client under `frontend/src/lib/api/` is **generated — never edit `schema.d.ts` by hand**.

```bash
# with the backend running:
./scripts/generate-api-client.sh
```

### Milestone 1 endpoints

| Method | Path | Auth |
|---|---|---|
| GET | `/api/health` | no |
| POST | `/api/auth/register` | no |
| POST | `/api/auth/login` | no |
| GET | `/api/auth/me` | bearer |
| GET | `/api/jobs` | bearer (own jobs only) |
| GET | `/api/jobs/{id}` | bearer (owner only; others get 404) |

### Background jobs caveat

Job **records** persist in SQLite (`processing_jobs`), but the runner that executes jobs will be in-process (`FastAPI BackgroundTasks`) for the prototype: **it does not survive backend restarts** — queued work is lost when the process stops, while finished status records remain. Durable workers (ARQ/RQ) come with the production-readiness milestone.

### Tests

```bash
cd backend
.venv/bin/python -m pytest tests -q   # auth, health, cross-user job isolation
```

### Verify the milestone-1 exit check

1. Start both apps with the commands above.
2. Open `http://localhost:3000`, register an account, and confirm you land on the dashboard with **System health → ok**.
3. Sign out, sign back in — session persists via `/api/auth/me`.
4. Cross-user check: register a second account in a private browser window; it must not see the first account's jobs (API returns 404 for another user's job id).

---

**Project Vision:** An AI social media manager that doesn't just create content, but learns how to create better content over time.
