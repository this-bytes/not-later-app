# Feature Specification: Context-Aware Task Optimizer

**Feature Branch**: `001-task-optimizer`
**Created**: 2026-01-08
**Status**: Draft
**Input**: User description: "Build a context-aware task management system that treats a user’s 'To-Do' list as a dynamic resource pool. Use an Optimization Engine to match tasks to available time slots based on external signals (Weather, Calendar, Energy Levels). The system must be modular (Optimizer separate), store tasks in PostgreSQL with JSONB metadata, use an event-driven Signal Service that emits SIGNAL_CHANGED events, be stateless (optimizer recomputable), and provide an API + Notifications."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Optimize Today's Plan (Priority: P1)

As a user, I want the system to generate a daily plan that fills free calendar slots with the best-fit tasks from my backlog given current Signals (Weather, Calendar, Energy), so I can get useful work scheduled without manual triage.

**Why this priority**: This delivers the core product value — automated context-aware scheduling — and is the basis for all other features.

**Independent Test**: Provide a backlog of tasks and a mock calendar with a free outdoor slot, then emit a Weather SIGNAL_CHANGED event marking rain; expect the optimizer to avoid outdoor tasks and place an indoor task in the slot.

**Acceptance Scenarios**:

1. **Given** a free timeslot flagged as Outdoor and current Weather = Clear, **When** the optimizer runs, **Then** an Outdoor-capable task (Environment=Outdoor) with Energy <= available is staged for that slot.
2. **Given** a previously staged Outdoor task and Weather changes to Rain (SIGNAL_CHANGED), **When** the Signal Service emits the change and the optimizer recalculates, **Then** the Outdoor task is moved to Blocked and replaced with a Best Fit Indoor task from Backlog, and the user receives a notification describing the swap.

---

### User Story 2 - Signals & Eventing (Priority: P2)

As a system integrator, I want a Signal Service that fetches and normalizes Weather and Calendar data and emits SIGNAL_CHANGED events on any relevant change so that the optimizer can react in near real-time.

**Why this priority**: Reliable signals are required for meaningful optimization decisions; the system must be event-driven to support dynamic swaps.

**Independent Test**: Run a Signal Service simulation that emits a Weather change and verify a SIGNAL_CHANGED event appears on the Redis event bus and that a subscribed optimizer receives and acts on it.

**Acceptance Scenarios**:

1. **Given** the Signal Service has current weather = Clear, **When** the external API reports Rain, **Then** the Signal Service emits SIGNAL_CHANGED with previous=Clear and current=Rain.
2. **Given** a SIGNAL_CHANGED for Weather, **When** the Optimizer is subscribed, **Then** it runs a stateless recompute and returns a new Daily Plan consistent with the changed signal.

---

### User Story 3 - Notifications & User Control (Priority: P3)

As a user, I want to receive notifications when the plan changes (swaps, blocked tasks, completed) and to be able to accept or revert a swap so I remain in control.

**Why this priority**: Users must be informed of automated changes to maintain trust and control.

**Independent Test**: Simulate a swap and verify the notification content is delivered via the configured channel and that an API call can accept or revert the swap.

**Acceptance Scenarios**:

1. **Given** the optimizer swapped Task A for Task B due to Weather, **When** the swap occurs, **Then** the user receives a notification containing the reason and a link or API endpoint to accept or revert.
2. **Given** the user reverts the swap via API, **When** the revert is accepted, **Then** the original task is restored to the slot and the plan is updated accordingly.

---

### Edge Cases

- What happens when no suitable replacement exists for a blocked task? (The blocked task remains Blocked and user is notified; optionally the optimizer can suggest a reschedule time.)
- How does the system handle conflicting calendar updates arriving while recompute is running? (Optimizer recompute is idempotent; it should re-run against the latest snapshot and log both results and decisions for traceability.)
- How are Hard Fixed tasks treated if an external signal would normally cause a swap? (Hard Fixed tasks must not be swapped unless explicitly allowed by the user via an API.)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Users MUST be able to create, read, update, and delete tasks in the backlog via API.
- **FR-002**: Tasks MUST support required metadata: Environment (Indoor/Outdoor), Weather suitability (Dry/Any), Tools required, Effort (Energy Level: Low/Med/High), estimated Duration, and Flexibility (Hard Fixed | Swappable).
- **FR-003**: Tasks MUST be persisted in PostgreSQL and include a `JSONB` metadata field to allow extensible signals and custom user attributes.
- **FR-004**: The Signal Service MUST fetch and normalize Weather (current + short forecast) and Calendar (free/busy) inputs and emit `SIGNAL_CHANGED` events to the event bus on meaningful changes.
- **FR-005**: The Optimizer MUST be stateless, accept a snapshot (Signals + Backlog + Calendar) and return a deterministic Daily Plan with clear task states (staged/blocked/active/completed).
- **FR-006**: Swap Logic: Given a Slot and a blocking Signal (e.g., Weather=Rain), the Optimizer MUST select a best-fit replacement task from Backlog where: Environment matches slot constraints, Energy <= available, Tools satisfied, Duration fits, and Flexibility allows swapping.
- **FR-007**: The system MUST provide REST API endpoints for plan recompute, fetching current plan, accepting/reverting swaps, and acknowledging notifications.
- **FR-008**: The system MUST publish task state transitions and swap events to an event bus (Redis) for integrations and auditing.
- **FR-009**: The Notification Worker MUST deliver user-facing messages about plan changes and expose pluggable delivery hooks (push, email, webhooks).
 - **FR-009**: The Notification Worker MUST deliver user-facing messages about plan changes and **initially** expose delivery hooks for **Webhooks and Discord (via webhook)**. Push and email are planned extensions for later phases.
- **FR-010**: The system MUST log auditable state transitions for tasks and optimization decisions (swap reason, prior state, post state, timestamp) and persist them for replay/debug.
- **FR-011**: The system MUST include contract tests validating Signal → Event → Optimizer flows and API contracts for swap/accept/revert operations.

*Unclear / Points needing clarification (limit 3):*
- **FR-CLAR-1**: Energy Level source: [NEEDS CLARIFICATION: Should Energy Level be user-entered (manual), derived from external signals/wearables, or both?] (Impacts signals and privacy scope.)
- **FR-CLAR-2**: Swap policy for Hard Fixed tasks: [NEEDS CLARIFICATION: Should Hard Fixed tasks be immutable (never swapped) or swappable with explicit user override?] (Impacts user control & UX.)
- **FR-CLAR-3**: Notification channels and priority: [NEEDS CLARIFICATION: Which channels must be supported initially (push/webhook/email)?] (Affects implementation scope and integration work.)

Resolved clarifications:

- **FR-CLAR-1 (resolved)**: Energy Level = **Both** — tasks and daily energy can be entered manually by users; the system is designed to accept optional integrations (wearables, third-party energy estimators) later. MVP will start with manual defaults and allow integrations as opt-in.
- **FR-CLAR-2 (resolved)**: Hard Fixed Swap Policy = **Swappable only with explicit user override** — the optimizer may propose swaps for Hard Fixed tasks but MUST not change them unless the user explicitly accepts the proposed change via the API or UI.
- **FR-CLAR-3 (resolved)**: Initial Notification Channels = **Webhooks + Discord** (Discord via webhook). The Notification Worker will support webhooks generically and provide a Discord webhook adapter for MVP.

### Key Entities *(include if feature involves data)*

- **Task**: Represents a user task. Attributes: id, title, description, metadata (JSONB) containing environment, weather, tools, effort (energy), duration estimate, flexibility, created_at, updated_at, state (backlog, staged, active, blocked, completed), history.
- **Signal**: Represents normalized context input (type: Weather/Calendar/Energy), value, source, timestamp.
- **Slot**: A calendar time block with attributes: start, end, constraints (environment, location), availability flag, and source calendar id.
- **Plan**: A collection of assigned slots to tasks for a day, plus the decisions that produced it (reasoning, timestamps).
- **User**: Ownership, preferences (notification channels, swap policies), authentication id.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: When a SIGNAL_CHANGED event affects today's plan, 95% of suitable swaps are computed and staged within 30 seconds of the event being visible to the Optimizer.
- **SC-002**: In 90% of swap scenarios where a replacement exists, the optimizer finds a replacement that satisfies Slot constraints (Environment/Duration/Energy) and marks it Staged.
- **SC-003**: Notifications about swaps are delivered through the user's primary channel within 2 minutes of the optimization decision (for at least 95% of cases during typical load).
- **SC-004**: Initial user acceptance: 70% of automatic swaps are accepted by users in the first 2 weeks of trials (measured during pilot — target to iterate).

## Assumptions

- Calendar integrations provide free/busy slots with sufficient granularity to schedule typical tasks (30m granularity default).
- Weather signals provide at least coarse classification: Clear, Rain, Snow, Wind, etc., and provide a short-term forecast window sufficient to make same-day decisions.
 - Users will be able to set a personal "available energy" level per day manually; the system will accept optional integrations later (opt-in) to derive or adjust energy automatically.

## Testing & Validation

- Unit tests for Task model, Signal normalization, and Optimizer predicate logic.
- Contract tests that simulate SIGNAL_CHANGED → event on Redis → optimizer recompute → result plan and verify expected swaps.
- Integration tests for API endpoints (create task, fetch plan, accept/revert swap) and end-to-end test that simulates a weather change causing a swap and verifying notification delivery (using a test webhook receiver).

---

**Next steps**: Resolve the three clarifications above, create the initial database migration (Postgres with JSONB), implement a minimal Signal Service and Optimizer skeleton with contract tests, and provide a sample docker-compose to run PostgreSQL + Redis + the service locally.

# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`
**Created**: [DATE]
**Status**: Draft
**Input**: User description: "$ARGUMENTS"

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.

  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently - e.g., "Can be fully tested by [specific action] and delivers [specific value]"]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief Title] (Priority: P2)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 3 - [Brief Title] (Priority: P3)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with an assigned priority]

### Edge Cases

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right edge cases.
-->

- What happens when [boundary condition]?
- How does system handle [error scenario]?

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST [specific capability, e.g., "allow users to create accounts"]
- **FR-002**: System MUST [specific capability, e.g., "validate email addresses"]
- **FR-003**: Users MUST be able to [key interaction, e.g., "reset their password"]
- **FR-004**: System MUST [data requirement, e.g., "persist user preferences"]
- **FR-005**: System MUST [behavior, e.g., "log all security events"]

<!-- CONSTITUTIONAL GUIDANCE: When the feature concerns tasking, signals, or optimization, include explicit requirements such as: -->
- **FR-XXX**: Tasks MUST be persisted in PostgreSQL and support a `JSONB` metadata column for extensible signals.
- **FR-XXX**: Signal inputs (Weather, Calendar) MUST be normalized by a Signal Service and changes MUST emit `SIGNAL_CHANGED` events.
- **FR-XXX**: The Optimizer MUST be stateless and able to recompute a Daily Plan from the current snapshot; Optimizer decision logic MUST be testable via contract tests.

*Example of marking unclear requirements:*

- **FR-006**: System MUST authenticate users via [NEEDS CLARIFICATION: auth method not specified - email/password, SSO, OAuth?]
- **FR-007**: System MUST retain user data for [NEEDS CLARIFICATION: retention period not specified]

### Key Entities *(include if feature involves data)*

- **[Entity 1]**: [What it represents, key attributes without implementation]
- **[Entity 2]**: [What it represents, relationships to other entities]

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: [Measurable metric, e.g., "Users can complete account creation in under 2 minutes"]
- **SC-002**: [Measurable metric, e.g., "System handles 1000 concurrent users without degradation"]
- **SC-003**: [User satisfaction metric, e.g., "90% of users successfully complete primary task on first attempt"]
- **SC-004**: [Business metric, e.g., "Reduce support tickets related to [X] by 50%"]
