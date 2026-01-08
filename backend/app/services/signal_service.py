import asyncio
import uuid
from typing import Dict, Any
from datetime import datetime

from ..adapters.weather_open_meteo import fetch_current_weather
from ..adapters.calendar_mock import get_mock_free_slots
from ..events import publisher


class SignalService:
    """Polls external providers and emits SIGNAL_CHANGED events when meaningful changes occur."""

    def __init__(self, poll_interval: int = 30):
        self.poll_interval = poll_interval
        self._last = {"weather": None, "calendar": None}

    async def _emit(self, event: Dict[str, Any]):
        topic = "signals.changed.v1"
        await publisher.publish(topic, event)

    async def poll(self):
        while True:
            try:
                weather = await fetch_current_weather()
                prev = self._last.get("weather")
                curr = weather.get("current")
                if prev != curr:
                    event = {
                        "id": str(uuid.uuid4()),
                        "type": "weather",
                        "previous": prev,
                        "current": curr,
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "source": "open-meteo",
                        "meta": weather.get("raw", {}),
                    }
                    await self._emit(event)
                    self._last["weather"] = curr

                # Calendar: mock free slots
                cal = get_mock_free_slots()
                # For simplicity, just compare counts
                prev_cal = self._last.get("calendar")
                if prev_cal != len(cal):
                    event = {
                        "id": str(uuid.uuid4()),
                        "type": "calendar",
                        "previous": prev_cal,
                        "current": len(cal),
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "source": "mock-calendar",
                        "meta": {"slots_count": len(cal)},
                    }
                    await self._emit(event)
                    self._last["calendar"] = len(cal)

            except Exception:
                # swallow exceptions in polling loop and continue
                pass
            await asyncio.sleep(self.poll_interval)
