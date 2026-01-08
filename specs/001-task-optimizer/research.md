# Research Findings: Context-Aware Task Optimizer

**Purpose**: Resolve open questions from the spec and plan (R1–R6) and capture decisions, rationale, and alternatives.

## R1 — Auth Strategy

- Decision: Use **JWT (Bearer)** for API authentication for users and **OAuth2** for calendar integrations (Google Calendar). Support token revocation and short-lived tokens for sensitive operations.
- Rationale: JWT provides simple stateless API auth for the backend and is easy to test; calendar integrations (Google) require OAuth2 authorization flows for access to users' calendars.
- Alternatives considered: Session-based auth (server-side storage) — more secure for revocation but adds server state; API key-only approach — insufficient for delegated calendar access.

## R2 — Weather Provider

- Decision: Start with **Open-Meteo** (free, permissive, forecast data) for MVP; plan to add adapters to support OpenWeatherMap or commercial providers if higher accuracy or global coverage is needed.
- Rationale: Open-Meteo is free and simple to integrate, sufficient for coarse-clear/rain classification required by MVP swap logic.
- Alternatives: OpenWeatherMap (paid tiers, richer data), Meteomatics (enterprise accuracy) — reserve as paid upgrades in case of pilot accuracy issues.

## R3 — Calendar Integration Pattern

- Decision: Primary integration = **Google Calendar (OAuth2)** to obtain free/busy and events; provide a CalDAV adapter for additional calendar providers later.
- Rationale: Google Calendar covers many users and provides a stable API for free/busy; OAuth2 is standard and maps to the auth plan.
- Alternatives: Use only CalDAV (more federated support) — adds implementation complexity and potentially inconsistent provider support.

## R4 — Notification Delivery Best Practices

- Decision: Implement a **generic webhook delivery** worker with retries and exponential backoff; add a **Discord webhook adapter** for content formatting. Events should be idempotent (include id & timestamp) and signed with an HMAC secret for verification.
- Rationale: Webhooks are flexible and allow users to integrate with Discord, home automation systems, or third-party services; implementing signing and retries addresses security and reliability concerns.
- Alternatives: Use a hosted notification provider (e.g., Pusher, Firebase) — faster for push but higher complexity and vendor lock-in.

## R5 — Event Schema (SIGNAL_CHANGED)

- Decision: Define `SIGNAL_CHANGED` as a JSON object with fields: `id` (uuid), `type` (weather|calendar|energy), `previous`, `current`, `timestamp` (ISO8601), `source` (provider), and optional `meta` for provider-specific fields. Topic: `signals.changed`.
- Rationale: Common schema simplifies consumers; including `id` and `timestamp` helps idempotency and debugging.
- Alternatives: More verbose typed events per signal type — introduces duplication; keep a common schema with `meta` to extend when needed.

## R6 — Data Retention & Privacy

- Decision (MVP): Retain task and plan decision history for **90 days** by default; allow admins/users to export or request deletion. Longer retention is configurable for deployments with compliance needs.
- Rationale: 90 days balances debugging and storage cost; user data deletion policy is necessary for GDPR compliance later.
- Alternatives: Indefinite retention (simpler implementation) — increases privacy risk; shorter retention (30 days) — may hamper debugging and user analytics.

---

## Summary & Next Steps

The research outputs resolve the key implementation unknowns and recommend pragmatic, low-cost approaches for MVP: JWT + OAuth2 auth, Open-Meteo + Google Calendar integrations, webhook/Discord notification delivery, a simple `SIGNAL_CHANGED` schema, and a 90-day retention policy. Next step: incorporate these decisions into `data-model.md`, `openapi.yaml`, and `quickstart.md` (Phase 1 design work).
