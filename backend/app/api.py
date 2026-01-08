from fastapi import APIRouter, HTTPException

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


# Placeholder endpoints (to be expanded):
@router.post("/tasks")
async def create_task(payload: dict):
    # TODO: Validate payload and insert into DB
    return {"status": "accepted", "payload": payload}

@router.get("/plan")
async def get_plan():
    # TODO: Return current staged plan
    return {"plan": []}

@router.post("/recompute")
async def recompute_plan():
    # TODO: Trigger optimizer recompute
    return {"status": "recompute_triggered"}
