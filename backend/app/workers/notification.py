import httpx
from typing import Dict


class NotificationWorker:
    def __init__(self):
        pass

    async def send_webhook(self, url: str, payload: Dict):
        async with httpx.AsyncClient() as client:
            await client.post(url, json=payload)

    async def send_discord(self, webhook_url: str, payload: Dict):
        # Discord expects content or embeds; we'll post simple content for the MVP
        data = {"content": payload.get("message", "")}
        await self.send_webhook(webhook_url, data)
