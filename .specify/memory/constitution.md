# Not Later App Constitution
<!-- Sync Impact Report
Version change: none -> 1.0.0
Modified principles: (added) Modular Logic → API-First Design → Event-Driven Signals & Stateless Processing → Data Layer & Observability → Test-First Discipline → Simplicity & Operational Readiness
Added sections: Implementation Constraints, Development Workflow & Quality Gates
Removed sections: none
Templates updated: .specify/templates/plan-template.md ✅ updated
.specify/templates/tasks-template.md ✅ updated
.specify/templates/spec-template.md ⚠ pending (recommended: add constitution-specific FR examples)
Follow-up TODOs: TODO(RATIFICATION_STAKEHOLDERS): confirm formal ratification signatories; TODO(DATA_RETENTION_POLICY): define retention period for task data
-->

## Core Principles

### I. Modular Logic & Extensibility (NON-NEGOTIABLE)
The system's decision logic (the "Optimizer") MUST be implemented as a separate, well-documented service or class with a clear interface. Extensions (for example: gamification, alternate optimization heuristics, or third‑party scoring engines) MUST be addable as plugins or post‑completion hooks without changing the optimizer's core contract.

### II. API‑First Design
All actions and state transitions (create/complete/skip/swap/stage tasks, fetch plan, acknowledge notifications) MUST be exposed as RESTful API endpoints and contract tested. Any UI or external agent (including game engines) MUST be able to operate the system entirely via these endpoints.

### III. Event‑Driven Signals & Stateless Processing
External context (Weather, Calendar, Energy) MUST be captured by a standalone Signal Service which NORMALIZES inputs and emits SIGNAL_CHANGED events to an event bus. The Optimizer MUST be stateless and able to recompute a Daily Plan from the current snapshot of Signals + Backlog at any time; optimizer operations MUST be idempotent.

### IV. Rich, Future‑Proof Data Model
The Task Backlog MUST be persisted in PostgreSQL. Task metadata MUST use a `JSONB` column to allow arbitrary future signals (e.g., "Mood", "XP", or vendor‑specific tags). Task states are an explicit state machine: `backlog`, `staged`, `active`, `blocked`, `completed` and transitions MUST be auditable.

### V. Observability, Testing & Contracts
All services MUST emit structured logs and metrics (request latencies, event rates, swap decisions). The system MUST have unit tests, integration tests, and contract tests for the API and the Signal → Optimizer interaction. Changes to optimization rules MUST include test cases and backfillable telemetry.

### VI. Simplicity & Explicit Trade‑offs
Design choices MUST favor clarity and testability over speculative flexibility. When complexity is necessary, it MUST be documented with rationale and a rollback/migration plan.

### VII. Operational Readiness
Deployments MUST be reproducible via Docker Compose for homelab deployment and include migration scripts, backup plans for data, and runbooks for managing the Redis event bus and PostgreSQL instances.

## Implementation Constraints & Security Requirements

**Technology Stack (Recommended, NOT exhaustive):**
- **Backend:** FastAPI (Python) — rapid iteration, native JSON handling
- **Persistence:** PostgreSQL (use `JSONB` for task metadata)
- **Messaging / Event Bus:** Redis (Streams or Pub/Sub) for SIGNAL_CHANGED events
- **Notifications:** Push gateway / Worker that can deliver device push or webhook callbacks
- **Containerization:** Docker Compose for development and homelab deployment

**Security & Operations:**
- Secrets MUST be stored in environment variables or a secret manager; do NOT commit secrets.
- Database access MUST be limited via network rules; backup & restore procedures MUST be tested quarterly.
- Sensitive user data policies (retention and export) MUST be defined; if unknown, file TODO(DATA_RETENTION_POLICY).
- Migration strategy: Schema changes MUST have reversible migrations and a migration playbook for production systems.

## Development Workflow & Quality Gates

- **Constitution Check (GATE):** Every `plan.md` MUST include a short checklist confirming the feature's compliance with these principles (data model, events, API endpoints, contract tests, and operational runbook). Plans that introduce architecture changes MUST include a backward-compatibility statement and migration plan.
- **Code Review:** All changes MUST have at least one approving reviewer and pass CI which runs lint, unit, contract, and integration tests.
- **Testing:** Tests must follow a test‑first approach where feasible. Contract tests between Signal Service → Event Bus → Optimizer MUST exist and be automated.
- **Releases:** Versioning follows semantic versioning for the constitution and for public APIs. Changes that alter API contracts MUST increment the MAJOR version and document migration instructions.


Amendments to this constitution MUST be made via Pull Request and include:

- A clear summary of the change and the rationale.
- A migration plan for any breaking behavior (data migrations, API changes, or operational procedures).
- Tests and automation changes required to keep the system compliant.
- At least two approving reviewers from the maintainers.

**Versioning policy (for the Constitution itself):**
- **MAJOR** change for incompatible redefinitions (removing or re‑scoping principles).
- **MINOR** change for adding principles or materially expanding guidance.
- **PATCH** change for clarifications, typos, or non‑semantic refinements.

**Compliance:** All feature plans MUST include a short "Constitution Check" and CI MUST verify the feature complies with the gates listed in `Development Workflow & Quality Gates`.

**Version**: 1.0.0 | **Ratified**: 2026-01-08 | **Last Amended**: 2026-01-08
