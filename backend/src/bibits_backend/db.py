import aiosqlite
from .config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS checkpoints (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  iteration INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  world_w INTEGER NOT NULL,
  world_h INTEGER NOT NULL,
  pop_size INTEGER NOT NULL,
  parquet_path TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_checkpoints_iteration ON checkpoints(iteration);
"""

async def init_db():
    async with aiosqlite.connect(settings.sqlite_path) as db:
        await db.executescript(SCHEMA)
        await db.commit()

async def list_checkpoints(limit: int = 200):
    async with aiosqlite.connect(settings.sqlite_path) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM checkpoints ORDER BY iteration DESC LIMIT ?",
            (limit,)
        )
        rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def insert_checkpoint(iteration: int, created_at: str, world_w: int, world_h: int, pop_size: int, parquet_path: str):
    async with aiosqlite.connect(settings.sqlite_path) as db:
        await db.execute(
            "INSERT INTO checkpoints(iteration, created_at, world_w, world_h, pop_size, parquet_path) VALUES(?,?,?,?,?,?)",
            (iteration, created_at, world_w, world_h, pop_size, parquet_path),
        )
        await db.commit()
