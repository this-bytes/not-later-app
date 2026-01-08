from typing import Dict, List


class Optimizer:
    """Stateless optimizer skeleton.

    Public method: compute_plan(snapshot) -> plan
    Snapshot includes: signals, backlog (tasks), calendar slots
    """

    def __init__(self):
        pass

    def compute_plan(self, snapshot: Dict) -> Dict:
        # Basic implementation of matching logic using the scoring rules from optimizer.md
        signals = snapshot.get("signals", {})
        weather = None
        if isinstance(signals, dict):
            weather = signals.get("weather", {}).get("current")

        backlog = snapshot.get("backlog", [])
        slots = snapshot.get("slots", [])

        # normalize effort mapping
        effort_map = {"Low": 1, "Med": 2, "High": 3}

        assignments = []
        decisions = []

        for slot in slots:
            slot_env = slot.get("environment")
            slot_duration = slot.get("duration_minutes", 60)

            candidates = []
            for t in backlog:
                meta = t.get("metadata", {})
                t_env = meta.get("environment")
                t_duration = meta.get("duration_minutes", t.get("duration_minutes", 60))
                effort = meta.get("effort", "Med")

                # Basic filters: tools and duration can be added; for now just compute score
                env_score = 100 if t_env == slot_env else 0
                duration_score = max(0, 100 - abs(t_duration - slot_duration))
                energy_margin = 0
                available_energy = signals.get("energy", {}).get("available", 3)
                energy_margin = max(0, (available_energy - effort_map.get(effort, 2))) * 10
                priority = meta.get("priority", 0)
                priority_bonus = priority * 50

                score = env_score + duration_score + energy_margin + priority_bonus
                candidates.append((score, t))

            # sort by score desc, then deterministic tie-breakers: lower duration, earlier created_at, lower id
            if candidates:
                candidates.sort(key=lambda x: (-x[0], x[1].get("duration_minutes", 0), x[1].get("created_at", ""), x[1].get("id", 0)))
                best = candidates[0][1]

                # If slot is Outdoor but weather is Rain/Snow, prefer Indoor tasks
                blocked = False
                if slot_env == "Outdoor" and weather in ("Rain", "Snow"):
                    # try to find an Indoor candidate
                    indoor_candidates = [c for c in candidates if c[1].get("metadata", {}).get("environment") == "Indoor"]
                    if indoor_candidates:
                        best = indoor_candidates[0][1]
                        decisions.append({"type": "swap", "reason": f"Weather {weather}", "slot": slot, "assigned": best})
                    else:
                        # no indoor candidate, leave blocked
                        blocked = True
                        decisions.append({"type": "blocked", "reason": f"Weather {weather}", "slot": slot})

                if not blocked:
                    assignments.append({"slot": slot, "task": best})

        plan = {"assignments": assignments}
        return {"plan": plan, "decisions": decisions}


def create_optimizer():
    return Optimizer()
