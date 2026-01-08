import json
import uuid
from datetime import date
from .db import AsyncSessionLocal
from ..models import plans, swaps, decisions


async def persist_plan(plan: dict) -> str:
    plan_id = str(uuid.uuid4())
    async with AsyncSessionLocal() as session:
        stmt = plans.insert().values(id=plan_id, date=date.today(), metadata=plan)
        await session.execute(stmt)
        # persist decisions and swaps if any
        for d in plan.get("decisions", []):
            swap_id = None
            if d.get("type") == "swap":
                swap_id = str(uuid.uuid4())
                await session.execute(swaps.insert().values(id=swap_id, plan_id=plan_id, slot_id=d.get("slot", {}).get("id"), from_task_id=d.get("slot", {}).get("task_id"), to_task_id=d.get("assigned", {}).get("id"), status="proposed", reason=d.get("reason")))
            await session.execute(decisions.insert().values(swap_id=swap_id, event_type=d.get("type"), payload=d))
        await session.commit()
    return plan_id
