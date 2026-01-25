import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from ..config import settings
from ..db import init_db, list_checkpoints
from ..experiment.trainer import run_experiment_forever
from .ws import stream_session

app = FastAPI(title="SlimeSignals Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO tighten for prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"ok": True, "docs": "/docs", "checkpoints": "/api/checkpoints", "ws": "/ws/session"}

@app.on_event("startup")
async def startup():
    await init_db()
    if settings.experiment_autorun == 1:
        asyncio.create_task(run_experiment_forever())

@app.get("/api/checkpoints")
async def api_checkpoints(limit: int = 200):
    return await list_checkpoints(limit=limit)
@app.get("/api/messages")
async def api_messages(iteration: int, limit: int = 5000):
    """Return message events from a specific checkpoint parquet.
    MVP: reads parquet file recorded at that iteration (or nearest previous).
    """
    import pandas as pd
    from ..db import list_checkpoints

    cps = await list_checkpoints(limit=5000)
    if not cps:
        return {"iteration": iteration, "events": []}

    # choose checkpoint with iteration <= requested, closest
    chosen = None
    for c in cps:
        if c["iteration"] <= iteration:
            chosen = c
            break
    if chosen is None:
        # if all are newer, pick oldest available
        chosen = cps[-1]

    path = chosen["parquet_path"]
    try:
        df = pd.read_parquet(path)
    except Exception:
        return {"iteration": chosen["iteration"], "events": []}

    if "t" in df.columns:
        # keep last `limit` rows
        if len(df) > limit:
            df = df.tail(limit)
    events = df.to_dict(orient="records")
    return {"iteration": chosen["iteration"], "events": events}


@app.websocket("/ws/session")
async def ws_session(websocket: WebSocket):
    await websocket.accept()
    await stream_session(websocket, settings.world_w, settings.world_h, settings.population_size, seed=42)

def main():
    import uvicorn
    uvicorn.run("bibits_backend.api.main:app", host=settings.backend_host, port=settings.backend_port, reload=(settings.app_env=="local"))

if __name__ == "__main__":
    main()
