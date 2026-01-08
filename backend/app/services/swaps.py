from .db import AsyncSessionLocal
from ..models import swaps, decisions
from datetime import datetime


async def accept_swap(swap_id: str):
    async with AsyncSessionLocal() as session:
        await session.execute(swaps.update().where(swaps.c.id == swap_id).values(status='accepted', updated_at=datetime.utcnow()))
        await session.execute(decisions.insert().values(swap_id=swap_id, event_type='accepted', payload={}, created_at=datetime.utcnow()))
        await session.commit()
    return True


async def revert_swap(swap_id: str):
    async with AsyncSessionLocal() as session:
        await session.execute(swaps.update().where(swaps.c.id == swap_id).values(status='reverted', updated_at=datetime.utcnow()))
        await session.execute(decisions.insert().values(swap_id=swap_id, event_type='reverted', payload={}, created_at=datetime.utcnow()))
        await session.commit()
    return True


async def create_swap(plan_id: str, slot_id: str, from_task_id: int, to_task_id: int, reason: str):
    async with AsyncSessionLocal() as session:
        res = await session.execute(swaps.insert().values(plan_id=plan_id, slot_id=slot_id, from_task_id=from_task_id, to_task_id=to_task_id, status='proposed', reason=reason).returning(swaps.c.id))
        row = res.fetchone()
        await session.commit()
        return row.id if row else None
