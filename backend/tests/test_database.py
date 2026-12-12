
import sqlite3

import pytest

import app.database.init_db as init_db_module
import app.database.seed as seed_module


@pytest.mark.asyncio
async def test_init_db_creates_tables(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(init_db_module, "DATABASE_PATH", db_path)

    await init_db_module.init_db()

    with sqlite3.connect(db_path) as db:
        tables = {
            row[0]
            for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert {"customers", "subscriptions", "transactions"}.issubset(tables)


@pytest.mark.asyncio
async def test_seed_database_is_idempotent(tmp_path, monkeypatch):
    db_path = tmp_path / "seed_test.db"

    monkeypatch.setattr(init_db_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(seed_module, "DATABASE_PATH", db_path)

    await init_db_module.init_db()

    await seed_module.seed_database()
    await seed_module.seed_database()

    with sqlite3.connect(db_path) as db:
        customers = db.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        subscriptions = db.execute(
            "SELECT COUNT(*) FROM subscriptions"
        ).fetchone()[0]

        transactions = db.execute(
            "SELECT COUNT(*) FROM transactions"
        ).fetchone()[0]

    assert customers == 3
    assert subscriptions == 3
    assert transactions == 4


@pytest.mark.asyncio
async def test_foreign_key_rejects_unknown_customer(tmp_path, monkeypatch):
    db_path = tmp_path / "foreign_key_test.db"
    monkeypatch.setattr(init_db_module, "DATABASE_PATH", db_path)

    await init_db_module.init_db()

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")

        with pytest.raises(sqlite3.IntegrityError):
            db.execute(
                """
                INSERT INTO subscriptions
                (customer_id, plan, status, start_date)
                VALUES (999, 'Pro', 'active', '2026-11-21')
                """
            )
