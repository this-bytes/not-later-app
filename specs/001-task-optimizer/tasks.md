---

# Tasks: Context-Aware Task Optimizer

**Input**: Design documents from `/specs/001-task-optimizer/`

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 [P] Initialize project structure and repo layout (create `backend/`, `specs/001-task-optimizer/` artifacts, CI skeleton) — `backend/`, `.github/workflows/`
- [ ] T002 [P] Add and pin dependencies in `backend/requirements.txt` & verify install in CI — `backend/requirements.txt`
- [ ] T003 [P] Add Docker Compose for local development (`docker-compose.yml`) and document quickstart — `docker-compose.yml`, `specs/001-task-optimizer/quickstart.md`
- [ ] T004 [P] Configure linting and formatting (black, isort, ruff) and pre-commit hooks — `.pre-commit-config.yaml`
- [ ] T005 [P] Add basic health and readiness endpoints (GET `/health`) — `backend/app/api.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

- [ ] T006 Setup DB migrations and initial SQL migration (`backend/migrations/0001_create_tasks.sql`) — `backend/migrations/0001_create_tasks.sql`
- [ ] T007 [P] Implement async DB engine and session helper — `backend/app/db.py`
- [ ] T008 [P] Create Task model and add JSONB `metadata` field (validate shape in app) — `backend/app/models.py`, `specs/001-task-optimizer/data-model.md`
- [ ] T009 Implement Alembic or migration orchestration and document migration steps — `backend/alembic/`
- [ ] T010 [P] Implement API routing and base endpoints (create/list/get/update/delete tasks scaffold) — `backend/app/api.py`
- [ ] T011 [P] Implement Redis client helper and event publisher/subscriber abstraction — `backend/app/events.py`
- [ ] T012 [P] Implement Signal Service skeleton with basic polling/emission hooks and tests (mockable) — `backend/app/services/signal_service.py`, `tests/unit/test_signal_service.py`
- [ ] T013 [P] Implement Optimizer skeleton with stateless `compute_plan(snapshot)` and unit tests — `backend/app/services/optimizer.py`, `tests/unit/test_optimizer.py`
- [ ] T014 [P] Implement Notification Worker skeleton (webhook + Discord adapter) and tests — `backend/app/workers/notification.py`, `tests/unit/test_notification.py`
- [ ] T015 Add JWT auth skeleton and OAuth2 calendar hook placeholders (auth flows documented) — `backend/app/auth.py`, `specs/001-task-optimizer/research.md`
- [ ] T016 Add CI jobs: lint, unit tests, contract test runner (`.github/workflows/ci.yml`)
 - [x] T021 Implement swap decision model and persistence (Swap proposals table and API) — `backend/migrations/*`, `backend/app/models.py`
 - [x] T041 Implement data retention policy & deletion/export API (default: 90 days) and tests — `backend/app/services/retention.py`, `tests/integration/test_retention.py`

**Checkpoint**: Foundation ready — DB, API skeleton, Redis, Signal/Optimizer/Notification skeletons in place and basic tests exist

---

## Phase 3: User Story 1 - Optimize Today's Plan (Priority: P1) 🎯 MVP

**Goal**: End-to-end: create tasks → run recompute → plan assigns a task to a slot; a Signal change triggers a swap where applicable.

### Tests
- [ ] T017 [P] [US1] Contract test: SIGNAL_CHANGED → Redis → Optimizer recompute returns expected swap outcome — `tests/contract/test_signal_optimizer.py`
- [ ] T018 [P] [US1] Integration test: Create tasks, create slot, run recompute, assert plan contains assignment — `tests/integration/test_recompute.py`

### Implementation
- [ ] T019 [P] [US1] Implement Task CRUD endpoints with DB transactions and validation of `metadata` schema — `backend/app/api.py`, `backend/app/services/tasks.py`
- [ ] T020 [US1] Implement plan recompute endpoint (POST `/recompute`) and a background worker that persists the plan and emits decision events — `backend/app/api.py`, `backend/app/services/plan.py`
- [ ] T022 [US1] Implement basic swap logic in Optimizer (predicate matching: environment, effort <= available, tools, duration, flexibility) — `backend/app/services/optimizer.py`
- [ ] T023 [US1] Ensure task state transitions (staged/blocked/active/completed) are persisted and emit events to Redis for downstream workers — `backend/app/services/plan.py`, `backend/app/events.py`

**Checkpoint**: Core user story functional and testable (end-to-end happy path)

---

## Phase 4: User Story 2 - Signals & Eventing (Priority: P2)

**Goal**: Signal Service fetches weather/calendar, emits `SIGNAL_CHANGED`; Optimizer reacts and recomputes plan.

### Tests
- [ ] T024 [P] [US2] Contract test for Signal Service emitting `SIGNAL_CHANGED` and Optimizer responding with expected plan changes — `tests/contract/test_signal_optimizer.py`

### Implementation
 - [x] T025 [P] [US2] Implement Open-Meteo weather adapter and mock provider for tests — `backend/app/adapters/weather_open_meteo.py`
 - [x] T026 [P] [US2] Implement Google Calendar adapter (OAuth2 flow) or mock free/busy provider for MVP — `backend/app/adapters/calendar_mock.py`
 - [x] T027 [P] [US2] Implement `SIGNAL_CHANGED` event schema and publisher, add versioning/meta fields — `backend/app/events.py`, `specs/001-task-optimizer/research.md`, `specs/001-task-optimizer/contracts/events/signal_changed.json`
 - [x] T028 [P] [US2] Implement worker to poll providers, detect meaningful changes, and publish `SIGNAL_CHANGED` events to Redis — `backend/app/services/signal_service.py`
 - [x] T029 [P] [US2] Wire Optimizer to subscribe to Redis (or use a recompute trigger) and run stateless recompute on event — `backend/app/services/signal_listener.py`

**Checkpoint**: Signals are normalized and drive optimizer recomputes in tests and staging

---

## Phase 5: User Story 3 - Notifications & User Control (Priority: P3)

**Goal**: Notify user of swaps and allow accept/revert via API

### Tests
- [ ] T030 [P] [US3] Integration test: Simulate a swap and assert a webhook/Discord message is delivered to a test receiver and accept/revert flows work — `tests/integration/test_swap_notification.py`

### Implementation
- [ ] T031 [P] [US3] Implement swap proposal persistence and API endpoints `/swaps/{id}/accept`, `/swaps/{id}/revert` with proper auth/validation — `backend/app/api.py`, `backend/app/services/swaps.py`
- [ ] T032 [P] [US3] Complete Notification Worker implementation with retries, HMAC signing, and Discord formatting — `backend/app/workers/notification.py`
- [ ] T033 [P] [US3] Implement user preference model and endpoints (webhooks list, discord webhook URL) — `backend/app/models.py`, `backend/app/api.py`
- [ ] T034 [US3] Implement the accept/revert flow integration (apply changes on accept, revert DB changes and notify on revert) — `backend/app/services/swaps.py`
 - [x] T031 [P] [US3] Implement swap proposal persistence and API endpoints `/swaps/{id}/accept`, `/swaps/{id}/revert` with proper auth/validation — `backend/app/api.py`, `backend/app/services/swaps.py`
 - [x] T032 [P] [US3] Complete Notification Worker implementation with retries, HMAC signing, and Discord formatting — `backend/app/workers/notification.py`
 - [x] T033 [P] [US3] Implement user preference model and endpoints (webhooks list, discord webhook URL) — `backend/app/models.py`, `backend/app/api.py`
 - [x] T034 [US3] Implement the accept/revert flow integration (apply changes on accept, revert DB changes and notify on revert) — `backend/app/services/swaps.py`

**Checkpoint**: Users receive notifications and can accept/revert swaps; flows are tested

---

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T035 Add structured logging and metrics (swap counts, decision latency) — `backend/app/logging.py`, instrumentation
- [ ] T036 Add Prometheus metrics exporter or simple metrics capture and dashboards — `observability/` or `backend/app/metrics.py`
- [ ] T037 Security review, secrets handling and configuration (no secrets in repo; doc in runbook) — `docs/runbook.md`
- [ ] T038 Add documentation: API docs, user docs for webhook/discord setup, operational runbook, and quickstart update — `docs/`
- [ ] T039 Add demo scenario and scripts to exercise end-to-end (e.g., `scripts/demo_swap.sh`) — `scripts/`
- [ ] T040 Prepare release notes and tag for the initial MVP delivery — `RELEASE.md`

---

## Dependencies & Execution Order

1. Phase 1 (Setup) tasks T001–T005 can run in parallel.
2. Phase 2 (Foundational) tasks T006–T016 must complete before Phase 3 and Phase 4 begin.
3. Phase 3 (US1) is the MVP focus and should be implemented first for demonstrable value. Phase 4 (US2) and Phase 5 (US3) can proceed in parallel after foundational tasks.
4. Contract tests (T017, T024) should be written and failing before implementing the corresponding flows.

## Parallel Opportunities

- Many tasks marked `[P]` (different files, independent) can run concurrently: T001, T002, T003, T004, T007, T008, T011, T012, T013, T014, T025, T026, T031, T032.

## Task Counts

- **Total tasks**: 40
- **Tasks in Phase 1**: 5
- **Tasks in Foundational (Phase 2)**: 11
- **Tasks in US1 (Phase 3)**: 7
- **Tasks in US2 (Phase 4)**: 5
- **Tasks in US3 (Phase 5)**: 4
- **Polish & Cross-Cutting**: 5

## Implementation Strategy (MVP first) ✅

1. Complete Phase 1 (Setup) and Phase 2 (Foundational) so the system can run locally and tests can execute.
2. Implement User Story 1 (US1) end-to-end (T019–T023) as the MVP deliverable and validate with contract/integration tests (T017, T018).
3. Implement Signals & Eventing (US2) to drive dynamic swaps (T025–T029).
4. Implement Notifications and accept/revert flows (US3) and wire user preferences (T031–T034).
5. Polish: add metrics, logging, runbooks, and demo scripts (T035–T040).

---

If you'd like, I can start by implementing the first blocking tasks (T015: JWT auth skeleton and OAuth hooks; T019: Task CRUD endpoints) and open a draft PR with tests and CI. Which tasks should I pick first? 🎯
