import asyncio
from typing import Dict


class SignalService:
    """Simple Signal Service skeleton that would fetch Weather/Calendar and emit SIGNAL_CHANGED events."""

    def __init__(self, publisher):
        self.publisher = publisher

    async def fetch_weather(self):
        # TODO: Integrate with a real weather API; for now return a stub
        return {"type": "weather", "value": "clear"}

    async def fetch_calendar(self):
        # TODO: Integrate calendar APIs and normalize free/busy
        return {"type": "calendar", "value": "free"}

    async def poll(self):
        # Example polling loop
        while True:
            weather = await self.fetch_weather()
            # TODO: Compare previous state and emit SIGNAL_CHANGED via publisher when changed
            await asyncio.sleep(30)
