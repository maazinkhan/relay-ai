import aiosqlite

from app.database.connection import DATABASE_PATH
from app.database.models import CREATE_TABLES


async def init_db():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON")
        await db.executescript(CREATE_TABLES)
        await db.commit()