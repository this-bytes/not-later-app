from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_recompute_assigns_indoor_task():
    snapshot = {
        "signals": {"weather": {"current": "Rain"}, "energy": {"available": 3}},
        "backlog": [
            {"id": 1, "metadata": {"environment": "Outdoor", "effort": "Low", "duration_minutes": 60}},
            {"id": 2, "metadata": {"environment": "Indoor", "effort": "Low", "duration_minutes": 60}},
        ],
        "slots": [{"id": "slot1", "environment": "Outdoor", "duration_minutes": 60}],
    }

    r = client.post("/recompute", json=snapshot)
    assert r.status_code == 200
    data = r.json()
    assert "plan" in data
    assignments = data["plan"].get("assignments", [])
    assert len(assignments) == 1
    assigned_task = assignments[0]["task"]
    assert assigned_task["metadata"]["environment"] == "Indoor"
