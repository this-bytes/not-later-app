import httpx
from typing import Dict


async def fetch_current_weather(lat: float = 0.0, lon: float = 0.0) -> Dict:
    """Fetch current weather from Open-Meteo and normalize to { 'current': 'Clear'|'Rain'|... }"""
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url)
        if r.status_code != 200:
            return {"current": "Unknown", "raw": {}}
        data = r.json()
        cw = data.get("current_weather", {})
        code = cw.get("weathercode", 0)

        # Very small mapping for MVP
        if code == 0:
            state = "Clear"
        else:
            # Treat all non-zero codes as precipitation for MVP simplicity
            state = "Rain"
        return {"current": state, "raw": cw}
