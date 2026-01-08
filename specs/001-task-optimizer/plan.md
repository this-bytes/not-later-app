# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a context-aware task optimization service that treats a user's To-Do backlog as a dynamic resource pool. The system will use a Signal Service to normalize external signals (Weather, Calendar, Energy) and emit SIGNAL_CHANGED events to Redis. A stateless Optimizer service will consume snapshots (Signals + Backlog + Calendar) and produce deterministic Daily Plans, using swap logic to replace blocked tasks (e.g., outdoor tasks during rain) with best-fit alternatives. The system is API‑first (FastAPI), stores tasks in PostgreSQL with a JSONB metadata column, and emits notifications via webhooks and Discord.

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.11
**Primary Dependencies**: FastAPI, SQLAlchemy (async), asyncpg, Alembic, Redis (redis-py), httpx, pytest
**Storage**: PostgreSQL (JSONB for task metadata)
**Testing**: pytest (unit, integration, contract tests)
**Target Platform**: Linux server / homelab; containerized via Docker Compose
**Project Type**: Backend API & workers (backend/); no first-party frontend in MVP (API-first)
**Performance Goals**: Optimizer must stage suitable swaps within 30s of receiving SIGNAL_CHANGED in 95% of cases; API p95 <200ms for fetch endpoints under light load; scale target for MVP pilot: 100-500 users (iteratively increased)
**Constraints**: Optimizer must be stateless and idempotent; user privacy for Energy integrations must be opt-in; initial notification channels restricted to webhooks and Discord (via webhook).
**Scale/Scope**: Pilot: 100-500 users; Medium-term: 10k users with batching and horizontal scaling of workers.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The following MUST be explicitly confirmed in every plan for features that touch tasking, signals, or the optimizer:

- **Data model**: Tasks persist in PostgreSQL and use a `JSONB` column for metadata where applicable.
- **Signals**: External inputs (Weather, Calendar, etc.) are captured by a Signal Service and normalized.
- **Events**: Signal changes emit `SIGNAL_CHANGED` events to the event bus (Redis), and plans that add signals document event schemas.
- **Optimizer**: Optimization logic is stateless and recomputable from a snapshot; plans that change optimizer heuristics MUST include unit tests and integration/contract tests demonstrating expected swap/decision outcomes.
- **API & Contracts**: All user-facing actions must be available via API endpoints and included in the contract tests.
- **Operational Runbook**: Plans that introduce infra changes must include a minimal runbook for deploying, migrating, and rolling back changes.

Any plan that cannot confirm these gates MUST document the reason and propose compensating controls or a migration path.

**Plan Check**: All constitution gates are satisfied by this plan: tasks persist in PostgreSQL with `JSONB`, Signals are consumed/normalized by a Signal Service, SIGNAL_CHANGED events will be published to Redis, the Optimizer is designed to be stateless (recompute API), API endpoints will be provided and contract-tested, and an operational runbook (quickstart + docker-compose) is included in Phase 1 deliverables.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: Use the Web application layout (backend + tests). Implementation lives under `backend/` with services (optimizer, signal worker, notification worker), models and migrations under `backend/migrations`, and tests under `tests/` (contract, integration, unit). No first-party frontend is part of the MVP — the API is designed for third‑party frontends.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None at this stage | N/A | N/A |

---

## Phase 0: Outline & Research

Purpose: Resolve remaining unknowns and produce `research.md` that records decisions, rationale, and alternatives for each NEEDS CLARIFICATION or architectural choice.

Identified research tasks:

- R1: Auth strategy — recommend JWT for API + OAuth2 for calendar integrations; document pros/cons and required UX flows.
- R2: Weather provider selection — evaluate Open-Meteo (free, permissive) vs OpenWeatherMap (richer paid tiers) vs commercial providers for forecast accuracy.
- R3: Calendar integration patterns — Google Calendar (OAuth2), CalDAV compatibility, and how to map free/busy to slots.
- R4: Notification delivery best practices — webhook idempotency, Discord rate limits, retries/backoff, and security (signing/verification).
- R5: Event schema design — define `SIGNAL_CHANGED` event schema and topic naming conventions; message size and serialization (JSON), versioning strategy.
 - R5: Event schema design — define `SIGNAL_CHANGED` event schema and topic naming conventions; message size and serialization (JSON), versioning strategy. **Canonical topic**: `signals.changed.v1` and schema `specs/001-task-optimizer/contracts/events/signal_changed.json`.
- R6: Data retention & privacy — define retention policy for task events and plan decisions (archive windows, GDPR considerations).

Outputs: `research.md` with Decision / Rationale / Alternatives entries for R1–R6. When research items are complete, Phase 1 design work will proceed.

---

## Phase 1: Design & Contracts

Prerequisite: `research.md` completed and all top-level clarifications resolved.

Deliverables:

- `data-model.md` (entities: Task, Signal, Slot, Plan, User) with field-level types and validation rules; migration SQL for initial schema (already drafted in `backend/migrations/0001_create_tasks.sql`).
- API contracts: OpenAPI spec in `specs/001-task-optimizer/contracts/openapi.yaml` covering endpoints for tasks, plan, recompute, swaps, accept/revert, notifications, and health.
- `quickstart.md`: local dev run instructions (docker-compose up, run migrations, run tests).

Phase 1 acceptance: Contract tests exist that simulate SIGNAL_CHANGED → Redis → Optimizer recompute and verify swap outcomes.

---

## Phase 2: Implementation Plan

High-level tasks (to be expanded into `tasks.md`):

1. Foundational (blocking): DB migrations, API skeleton, Signal worker, Optimizer skeleton, Notification worker, Redis setup, CI test jobs.
2. Implement core flow (US1): create tasks API, snapshot endpoint for recompute, implement simple predicate-based swap logic, ensure plan persistence and events.
3. Signals & Eventing (US2): integrate a weather provider adapter (mock for tests), calendar adapter (mockable), and ensure SIGNAL_CHANGED events trigger recompute.
4. Notifications (US3): implement webhook + Discord adapter, ensure notification worker reacts to swap events and sends messages.
5. Tests & Observability: add unit, integration, and contract tests; add metrics and structured logs for swap decisions.

---

## Milestones & Timeline (estimate)

- Week 0: Research complete, Phase 1 docs (`data-model.md`, `openapi.yaml`, `quickstart.md`) ready.
- Week 1–2: Foundational implementation, DB migrations, API endpoints, basic optimizer logic and tests.
- Week 3: Signal integrations, event emission, simple end-to-end test (weather change causes swap + notification).
- Week 4: Polish, contract tests, CI, demo scenario and pilot deploy in homelab.

---

## Next Steps (this sprint)

1. Complete Phase 0 by running research tasks and authoring `research.md` (R1–R6). (In progress)
2. Once research is complete, produce `data-model.md` and OpenAPI contract. (Phase 1)
3. Implement foundational tasks and basic end-to-end happy path (Phase 2).
