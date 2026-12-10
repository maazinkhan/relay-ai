import aiosqlite
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parents[2] / "data" / "relay.db"


async def get_db():

    db = await aiosqlite.connect(DATABASE_PATH)
    try:        
        db.row_factory = aiosqlite.Row
        await db.execute("PRAGMA foreign_keys = ON")
        yield db
    finally:
        await db.close()