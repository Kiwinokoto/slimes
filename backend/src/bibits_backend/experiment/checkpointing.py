import os
from datetime import datetime, timezone
import pandas as pd
from ..config import settings
from ..db import insert_checkpoint

def ensure_dirs():
    os.makedirs(settings.parquet_dir, exist_ok=True)
    os.makedirs(os.path.dirname(settings.sqlite_path), exist_ok=True)

async def save_checkpoint(iteration: int, world_w: int, world_h: int, pop_size: int, msg_samples: list[dict]):
    ensure_dirs()
    ts = datetime.now(timezone.utc).isoformat()
    parquet_path = f"{settings.parquet_dir}/messages_iter_{iteration}.parquet"
    pd.DataFrame(msg_samples).to_parquet(parquet_path, index=False)
    await insert_checkpoint(iteration, ts, world_w, world_h, pop_size, parquet_path)
