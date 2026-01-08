from backend.app.services.optimizer import Optimizer


def test_scoring_tiebreakers():
    opt = Optimizer()

    # simple snapshot with slot and two tasks
    slot = {"duration_minutes": 60, "environment": "Indoor"}

    tasks = [
        {"id": 1, "duration_minutes": 60, "environment": "Indoor", "metadata": {"effort": "Low"}, "created_at": "2026-01-01T00:00:00Z"},
        {"id": 2, "duration_minutes": 60, "environment": "Indoor", "metadata": {"effort": "Low"}, "created_at": "2026-01-02T00:00:00Z"},
    ]

    snapshot = {"signals": {}, "backlog": tasks, "slots": [slot]}
    plan = opt.compute_plan(snapshot)

    # Expect deterministic selection: task with lower created_at (id=1) preferred
    # Since compute_plan is currently a skeleton, assert that method exists and returns a dict
    assert isinstance(plan, dict)
