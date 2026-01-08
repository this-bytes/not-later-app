from typing import List, Dict
from datetime import datetime, timedelta


def get_mock_free_slots(user_id: str = "default", date_str: str = None) -> List[Dict]:
    # Return a small set of sample slots for testing and local dev
    base = datetime.utcnow().replace(hour=9, minute=0, second=0, microsecond=0)
    return [
        {"id": "slot-1", "start": base.isoformat(), "end": (base + timedelta(minutes=60)).isoformat(), "environment": "Outdoor", "duration_minutes": 60},
        {"id": "slot-2", "start": (base + timedelta(hours=1)).isoformat(), "end": (base + timedelta(hours=2)).isoformat(), "environment": "Indoor", "duration_minutes": 60},
    ]
