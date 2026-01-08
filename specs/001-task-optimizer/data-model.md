# Data Model: Context-Aware Task Optimizer

This document captures the primary entities, fields, and validation rules for the feature.

## Entities

- **Task**
  - id: integer (PK)
  - title: string (required)
  - description: text
  - metadata: JSONB (required) — structured schema below
  - state: enum(`backlog`, `staged`, `active`, `blocked`, `completed`)
  - created_at, updated_at: timestamps

  **Task.metadata (recommended shape)**
  - environment: `Indoor` | `Outdoor`
  - weather: `Dry` | `Any` (what weather needed to do task)
  - tools: list of strings (e.g., ["Internet", "Power Tools"])
  - effort: `Low` | `Med` | `High` (Energy requirement)
  - duration_minutes: integer (estimated)
  - flexibility: `HardFixed` | `Swappable`
  - custom: object (open extension for future signals like mood/xp)

- **Signal**
  - id: uuid
  - type: `weather` | `calendar` | `energy` | string
  - previous: variant
  - current: variant
  - source: string (e.g., `open-meteo`)
  - timestamp: ISO8601
  - meta: object (provider-specific fields)

- **Slot**
  - id: uuid
  - start: timestamp
  - end: timestamp
  - constraints: object (e.g., environment preferences)
  - calendar_id: optional string (origin calendar)

- **Plan**
  - id: uuid
  - date: date
  - assignments: array of {slot_id, task_id, decision}
  - decisions: list of decision objects (swap reason, timestamp)

- **User**
  - id: uuid
  - email: string
  - preferences: { notification_webhooks: [url], discord_webhook: url, energy_input_type: manual|integrated }

## Validation Rules
- Tasks must include `duration_minutes` and `effort` to be considered for assignment.
- HardFixed tasks cannot be swapped without explicit user acceptance.
- Optimizer must validate that candidate tasks fit slot duration and satisfy tools/environment constraints.

## Migrations
- Initial migration creates `tasks` table with `metadata` as `JSONB` and `state` as `TEXT` constrained by application logic (use CHECK or an enum migration later if desired).
