# Project Plan

Check a task only when its result has been verified. Check a milestone only when all of its tasks are complete and its exit check passes, if one is listed. Record completed changes in [PROGRESS.md](PROGRESS.md) with the branch ID, base commit, and PR or commit reference. See [README.md](README.md) for the product vision and [STRUCTURE.md](STRUCTURE.md) for architecture.

- [x] **0. Project documentation**
  - [x] Add the product README and architecture proposal.
  - [x] Add a progress log with Git references.

- [ ] **1. Application foundation**
  - [ ] Set up the Next.js frontend and single FastAPI backend; document local setup and environment variables.
  - [ ] Add a health endpoint and connect the frontend with a client generated from FastAPI's OpenAPI schema.
  - [ ] Configure SQLite and migrations; add users, secure registration and login, and server-side ownership checks.
  - [ ] Add persistent job records and an authenticated status endpoint. Document that the initial in-process runner does not survive restarts.
  - [ ] **Exit check:** Start both apps from the documented instructions; verify login, health, and that one user cannot read another user's job.

- [ ] **2. Media library**
  - [ ] Implement resumable uploads with size and duration limits, FFprobe validation, checksums, and server-generated paths.
  - [ ] Save originals via `StorageBackend` and keep metadata in the database; list, preview, organize, and delete owned assets.
  - [ ] Clean up abandoned uploads and derived files; test cross-user access restrictions.
  - [ ] **Exit check:** Resume an interrupted upload, preview the saved video, and delete it without leaving artifacts.

- [ ] **3. Video analysis and AI manager**
  - [ ] Queue analysis when an upload completes; expose progress, errors, and bounded retries.
  - [ ] Generate thumbnails, sample frames, detect segments, and store labels with timestamps, confidence, and model version.
  - [ ] Let creators correct labels and make the manager suggest usable footage or ask for missing footage.
  - [ ] **Exit check:** Upload a test clip, see its analysis complete, correct a label, and verify the manager uses the correction.

- [ ] **4. Reel creation and review**
  - [ ] Create projects and select clip ranges without modifying originals.
  - [ ] Render vertical exports in the background with FFmpeg; track versions, enforce resource limits, and respect audio licensing.
  - [ ] Let creators preview, download, and approve a specific export version.
  - [ ] **Exit check:** Turn uploaded footage into a playable vertical Reel that can be approved and downloaded without Instagram access.

- [ ] **Parallel track: Meta developer setup (start alongside milestone 1)**
  - [ ] Configure a Meta app, professional Instagram test account, and test users.
  - [ ] Confirm required permissions and current review requirements; prepare privacy policy and data deletion flows.
  - [ ] Submit required permissions for review and record the outcome before enabling live features.

- [ ] **5. Instagram insights and publishing**
  - [ ] Connect eligible accounts, encrypt stored tokens, and support refresh, reconnect, and disconnect.
  - [ ] Collect available account and Reel insights on a schedule and store snapshots.
  - [ ] Publish only approved exports through supported endpoints, with duplicate protection on retry.
  - [ ] **Exit check:** On an authorized test account, publish an approved Reel once, verify a retry doesn't duplicate it, and retrieve available insights. Keep manual export available if permissions are missing.

- [ ] **6. Research and learning**
  - [ ] Identify permitted research sources and document data and licensing limits.
  - [ ] Combine trends, account results, and available footage into recommendations the creator can review.
  - [ ] Record creator feedback and performance outcomes; use them to improve future suggestions without treating correlation as causation.
  - [ ] **Exit check:** Trace a recommendation to its inputs and verify that recorded feedback is reflected in a later recommendation.

- [ ] **7. Production readiness**
  - [ ] Decide when to move from SQLite, local storage, and in-process jobs to PostgreSQL, object storage, and durable workers.
  - [ ] Verify backups and restore, data deletion, retention, rate limits, and secret handling in staging.
  - [ ] Add CI checks for tests, lint, and API client drift; document monitoring and rollback.
  - [ ] **Exit check:** Pass the staging smoke tests and verify recovery before opening public access.
