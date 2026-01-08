from fastapi import FastAPI

from . import api

app = FastAPI(title="Not Later - Task Optimizer")


@app.on_event("startup")
async def startup_event():
    # Initialize background workers
    from .services.signal_service import SignalService
    from .services.signal_listener import subscribe_loop
    import asyncio

    # start signal polling loop
    service = SignalService()
    app.state._signal_poll_task = asyncio.create_task(service.poll())

    # start redis subscription listener
    app.state._signal_sub_task = asyncio.create_task(subscribe_loop())


@app.on_event("shutdown")
async def shutdown_event():
    # Cancel background tasks
    for name in ("_signal_poll_task", "_signal_sub_task"):
        t = getattr(app.state, name, None)
        if t:
            t.cancel()


app.include_router(api.router)
