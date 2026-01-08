import os
import json
from typing import Any, Dict

import redis.asyncio as redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")


class EventPublisher:
    def __init__(self, url: str = REDIS_URL):
        self._client = redis.from_url(url)

    async def publish(self, topic: str, event: Dict[str, Any]):
        await self._client.publish(topic, json.dumps(event))


publisher = EventPublisher()
