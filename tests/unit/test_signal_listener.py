import asyncio
import json

import pytest

from backend.app.services.signal_listener import _handle_message


@pytest.mark.asyncio
async def test_handle_message_triggers_recompute(monkeypatch):
    published = []

    async def fake_publish(topic, payload):
        published.append((topic, payload))

    # monkeypatch publisher.publish
    from backend.app import events
    events.publisher.publish = fake_publish

    async def fake_persist(plan):
        return "plan-123"

    monkeypatch.setattr('backend.app.services.signal_listener.persist_plan', fake_persist)

    event = {"id": "x1", "type": "weather", "previous": "Clear", "current": "Rain", "timestamp": "now", "source": "test", "meta": {"backlog": [{"id": 2, "metadata": {"environment": "Indoor", "duration_minutes": 60}}]}}
    await _handle_message(json.dumps(event))

    # Expect a 'plans.updated.v1' published
    assert any(t == 'plans.updated.v1' for t, _ in published)
