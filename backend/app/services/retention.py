from datetime import datetime, timedelta
from .db import AsyncSessionLocal
from sqlalchemy import delete
from ..models import plans, decisions


async def purge_old_data(retention_days: int = 90):
    cutoff = datetime.utcnow() - timedelta(days=retention_days)
    async with AsyncSessionLocal() as session:
        # Delete decisions older than cutoff
        await session.execute(delete(decisions).where(decisions.c.created_at < cutoff))
        # Delete plans older than cutoff (will cascade swaps via FK)
        await session.execute(delete(plans).where(plans.c.created_at < cutoff))
        await session.commit()
