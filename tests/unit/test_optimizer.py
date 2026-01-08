from backend.app.services.optimizer import Optimizer


def test_compute_plan_swaps_on_weather_change():
    opt = Optimizer()
    snapshot = {
        "signals": {"weather": {"current": "Rain"}, "energy": {"available": 3}},
        "backlog": [
            {"id": 1, "metadata": {"environment": "Outdoor", "effort": "Low", "duration_minutes": 60}},
            {"id": 2, "metadata": {"environment": "Indoor", "effort": "Low", "duration_minutes": 60}},
        ],
        "slots": [{"id": "slot1", "environment": "Outdoor", "duration_minutes": 60}],
    }

    result = opt.compute_plan(snapshot)
    plan = result.get("plan", {})
    assignments = plan.get("assignments", [])
    # Expect that an Indoor task was assigned instead of Outdoor due to Rain
    assert len(assignments) == 1
    assigned_task = assignments[0]["task"]
    assert assigned_task["metadata"]["environment"] == "Indoor"
