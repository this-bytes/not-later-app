from fastapi import FastAPI

from . import api

app = FastAPI(title="Not Later - Task Optimizer")


@app.on_event("startup")
async def startup_event():
    # TODO: Initialize DB connection, Redis client, background workers
    pass


@app.on_event("shutdown")
async def shutdown_event():
    # TODO: Cleanup connections
    pass


app.include_router(api.router)
