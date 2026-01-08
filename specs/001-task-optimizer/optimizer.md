# Optimizer Scoring & Tie-breakers (MVP)

Purpose: Define a deterministic scoring function and tie-breaker rules for selecting the "best-fit" task when multiple candidates match slot constraints.

Scoring function (example, additive):

- environment_match: +100 if task.environment == slot.environment else 0
- duration_score: 100 - abs(task.duration_minutes - slot.duration_minutes)  (clamped at 0)
- energy_margin_score: (available_energy - task.energy_required_level_value) * 10 (if positive)
- priority_bonus: task.priority * 50 (optional user priority)

Total score = environment_match + duration_score + max(0, energy_margin_score) + priority_bonus

Deterministic tie-breakers (apply in order):

1. Prefer lower duration_minutes
2. Prefer earlier `created_at`
3. Prefer lower `id` (stable deterministic ordering)

Notes:
- Energy levels should be normalized to numeric values for scoring (Low=1, Med=2, High=3) in the MVP.
- This is a minimal example; the scoring function should be encapsulated so alternate heuristics can be plugged in later.
