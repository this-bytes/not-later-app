import hmac
import hashlib
import os
import json
import asyncio
from typing import Dict, Any, List

import httpx

from .db import AsyncSessionLocal
from ..models import user_preferences

WEBHOOK_SECRET = os.getenv("NOTLATER_WEBHOOK_SECRET", "notlater-webhook-secret")


async def _post_with_retries(url: str, payload: Dict[str, Any], max_retries: int = 3):
    async with httpx.AsyncClient(timeout=10) as client:
        for attempt in range(max_retries):
            try:
                await client.post(url, json=payload)
                return True
            except Exception:
                await asyncio.sleep(2 ** attempt)
        return False


def _sign_payload(payload: Dict[str, Any]) -> str:
    body = json.dumps(payload, separators=(',', ':')).encode()
    sig = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    return sig


async def notify_swap_proposed(user_id: int, swap_payload: Dict[str, Any]):
    async with AsyncSessionLocal() as session:
        stmt = user_preferences.select().where(user_preferences.c.user_id == user_id)
        result = await session.execute(stmt)
        pref = result.fetchone()
        if not pref:
            return False
        webhooks = pref.webhooks or []
        discord = pref.discord_webhook

    payload = {"type": "swap_proposed", "payload": swap_payload}
    sig = _sign_payload(payload)

    # send to webhooks
    for url in webhooks:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                await client.post(url, json=payload, headers={"X-Signature": sig})
        except Exception:
            pass

    # send to discord webhook if present
    if discord:
        data = {"content": swap_payload.get("message", "Plan changed")}
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                await client.post(discord, json=data)
        except Exception:
            pass

    return True
