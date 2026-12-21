from datetime import date

import aiosqlite
import pytest

import app.database.connection as connection_module
import app.database.init_db as init_db_module
import app.database.seed as seed_module

from app.tools.refund_tools import process_refund


async def setup_test_database(tmp_path, monkeypatch):
    db_path = tmp_path / "refund_processing_test.db"

    monkeypatch.setattr(connection_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(init_db_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(seed_module, "DATABASE_PATH", db_path)

    await init_db_module.init_db()
    await seed_module.seed_database()

    # Make Alex's successful transaction eligible for our fixed test date.
    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            "UPDATE transactions SET created_at = ? WHERE id = 1",
            ("2026-11-15",),
        )
        await db.commit()

    return db_path


@pytest.mark.asyncio
async def test_process_refund_successfully(tmp_path, monkeypatch):
    db_path = await setup_test_database(tmp_path, monkeypatch)

    result = await process_refund(
        customer_id=1,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    assert result["processed"] is True
    assert result["amount"] == 49.99
    assert result["status"] == "refunded"

    async with aiosqlite.connect(db_path) as db:
        cursor = await db.execute(
            "SELECT status FROM transactions WHERE id = 1"
        )
        status = await cursor.fetchone()

    assert status[0] == "refunded"


@pytest.mark.asyncio
async def test_cannot_process_same_refund_twice(tmp_path, monkeypatch):
    await setup_test_database(tmp_path, monkeypatch)

    first_result = await process_refund(
        customer_id=1,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    second_result = await process_refund(
        customer_id=1,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    assert first_result["processed"] is True
    assert second_result["processed"] is False
    assert "already been refunded" in second_result["reason"]


@pytest.mark.asyncio
async def test_cannot_refund_failed_transaction(tmp_path, monkeypatch):
    await setup_test_database(tmp_path, monkeypatch)

    result = await process_refund(
        customer_id=1,
        transaction_id=2,
        as_of=date(2026, 11, 23),
    )

    assert result["processed"] is False
    assert "Only successful transactions" in result["reason"]


@pytest.mark.asyncio
async def test_cannot_refund_another_customers_transaction(
    tmp_path, monkeypatch
):
    await setup_test_database(tmp_path, monkeypatch)

    result = await process_refund(
        customer_id=2,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    assert result["processed"] is False
    assert result["reason"] == "Transaction not found for this customer"