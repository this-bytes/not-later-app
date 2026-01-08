from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import insert, select
from .schemas import TaskCreate, TaskOut, Token
from .auth import create_access_token, get_password_hash, verify_password
from .db import AsyncSessionLocal
from .models import task, users, user_preferences
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post("/tasks", response_model=TaskOut)
async def create_task(payload: TaskCreate):
    async with AsyncSessionLocal() as session:
        stmt = insert(task).values(title=payload.title, description=payload.description, metadata=payload.metadata).returning(task.c.id, task.c.title, task.c.description, task.c.metadata)
        result = await session.execute(stmt)
        await session.commit()
        row = result.fetchone()
        return {"id": row.id, "title": row.title, "description": row.description, "metadata": row.metadata}


@router.get("/tasks")
async def list_tasks():
    async with AsyncSessionLocal() as session:
        stmt = select(task)
        result = await session.execute(stmt)
        rows = result.fetchall()
        return [{"id": r.id, "title": r.title, "description": r.description, "metadata": r.metadata} for r in rows]


@router.get("/plan")
async def get_plan():
    # TODO: Return current staged plan
    return {"plan": []}


from fastapi import Body


@router.post("/recompute")
async def recompute_plan(snapshot: dict = Body(...)):
    # Snapshot expected: { signals: {...}, backlog: [...], slots: [...] }
    from .services.optimizer import create_optimizer
    from .services.plan import persist_plan

    optimizer = create_optimizer()
    result = optimizer.compute_plan(snapshot)
    plan = result.get("plan", {})
    decisions = result.get("decisions", [])

    # persist plan and decisions
    try:
        plan_id = await persist_plan({"plan": plan, "decisions": decisions, "snapshot": snapshot})
    except Exception:
        # DB may be unavailable in some test environments; still return computed plan
        plan_id = None

    return {"plan_id": plan_id, "plan": plan, "decisions": decisions}


# Auth endpoints (minimal skeleton)
@router.post("/auth/register", response_model=Token)
async def register(username: str, password: str):
    hashed = get_password_hash(password)
    async with AsyncSessionLocal() as session:
        stmt = insert(users).values(username=username, hashed_password=hashed).returning(users.c.id)
        await session.execute(stmt)
        await session.commit()
    access_token = create_access_token(data={"sub": username})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/auth/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    async with AsyncSessionLocal() as session:
        stmt = select(users).where(users.c.username == form_data.username)
        result = await session.execute(stmt)
        row = result.fetchone()
        if not row or not verify_password(form_data.password, row.hashed_password):
            raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": form_data.username})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/swaps/{swap_id}/accept")
async def accept_swap_endpoint(swap_id: str):
    from .services.swaps import accept_swap
    from .services.notifications import notify_swap_proposed
    # apply swap
    await accept_swap(swap_id)
    # notify users - in MVP we'll broadcast a simple message (no auth)
    await notify_swap_proposed(1, {"swap_id": swap_id, "message": "Swap accepted"})
    return {"status": "accepted", "swap_id": swap_id}


@router.post("/swaps/{swap_id}/revert")
async def revert_swap_endpoint(swap_id: str):
    from .services.swaps import revert_swap
    from .services.notifications import notify_swap_proposed
    await revert_swap(swap_id)
    await notify_swap_proposed(1, {"swap_id": swap_id, "message": "Swap reverted"})
    return {"status": "reverted", "swap_id": swap_id}


@router.post("/users/{user_id}/preferences")
async def set_user_preferences(user_id: int, prefs: dict):
    async with AsyncSessionLocal() as session:
        stmt = user_preferences.insert().values(user_id=user_id, webhooks=prefs.get("webhooks", []), discord_webhook=prefs.get("discord_webhook"))
        await session.execute(stmt)
        await session.commit()
    return {"status": "saved", "user_id": user_id}
