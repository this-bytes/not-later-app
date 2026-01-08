import asyncio
import json
from typing import Dict

import redis.asyncio as redis

from ..events import publisher
from .optimizer import create_optimizer
from .plan import persist_plan
from ..adapters.calendar_mock import get_mock_free_slots

REDIS_URL = 'redis://localhost:6379'
TOPIC = 'signals.changed.v1'


async def _handle_message(message: str):
    try:
        event = json.loads(message)
    except Exception:
        return

    # Build snapshot from event + current backlog (for MVP use backlog from event's meta or external DB later)
    # For now, construct a snapshot with mock calendar and a small backlog if provided in meta
    snapshot = {"signals": {event['type']: {'current': event['current']}}, 'backlog': event.get('meta', {}).get('backlog', []), 'slots': get_mock_free_slots()}

    optimizer = create_optimizer()
    result = optimizer.compute_plan(snapshot)
    plan = result.get('plan', {})
    decisions = result.get('decisions', [])

    # persist plan (best-effort)
    try:
        plan_id = await persist_plan({'plan': plan, 'decisions': decisions, 'snapshot': snapshot})
    except Exception:
        plan_id = None

    # publish a plan.updated event
    await publisher.publish('plans.updated.v1', {'id': plan_id, 'plan': plan})


async def subscribe_loop():
    client = redis.from_url(REDIS_URL)
    pubsub = client.pubsub()
    await pubsub.subscribe(TOPIC)
    async for msg in pubsub.listen():
        if msg is None:
            continue
        if msg.get('type') != 'message':
            continue
        data = msg.get('data')
        if isinstance(data, bytes):
            data = data.decode()
        await _handle_message(data)
