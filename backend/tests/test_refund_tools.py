from datetime import date

import aiosqlite
import pytest

import app.database.connection as connection_module
import app.database.init_db as init_db_module
import app.database.seed as seed_module

from app.tools.refund_tools import check_refund_eligibility


async def setup_test_database(tmp_path, monkeypatch):
    db_path = tmp_path / "refund_tools_test.db"

    monkeypatch.setattr(connection_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(init_db_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(seed_module, "DATABASE_PATH", db_path)

    await init_db_module.init_db()
    await seed_module.seed_database()

    return db_path


@pytest.mark.asyncio
async def test_successful_transaction_within_14_days_is_eligible(
    tmp_path, monkeypatch
):
    db_path = await setup_test_database(tmp_path, monkeypatch)

    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            "UPDATE transactions SET created_at = ? WHERE id = 1",
            ("2026-11-15",),
        )
        await db.commit()

    result = await check_refund_eligibility(
        customer_id=1,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    assert result["eligible"] is True
    assert result["amount"] == 49.99
    assert result["days_since_transaction"] == 8


@pytest.mark.asyncio
async def test_failed_transaction_is_not_eligible(tmp_path, monkeypatch):
    await setup_test_database(tmp_path, monkeypatch)

    result = await check_refund_eligibility(
        customer_id=1,
        transaction_id=2,
        as_of=date(2026, 11, 23),
    )

    assert result["eligible"] is False
    assert "Only successful transactions" in result["reason"]


@pytest.mark.asyncio
async def test_transaction_older_than_14_days_is_not_eligible(
    tmp_path, monkeypatch
):
    db_path = await setup_test_database(tmp_path, monkeypatch)

    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            "UPDATE transactions SET created_at = ? WHERE id = 1",
            ("2026-11-01",),
        )
        await db.commit()

    result = await check_refund_eligibility(
        customer_id=1,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    assert result["eligible"] is False
    assert "within 14 calendar days" in result["reason"]


@pytest.mark.asyncio
async def test_already_refunded_transaction_is_not_eligible(
    tmp_path, monkeypatch
):
    db_path = await setup_test_database(tmp_path, monkeypatch)

    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            "UPDATE transactions SET status = 'refunded' WHERE id = 1"
        )
        await db.commit()

    result = await check_refund_eligibility(
        customer_id=1,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    assert result["eligible"] is False
    assert "already been refunded" in result["reason"]


@pytest.mark.asyncio
async def test_customer_cannot_check_another_customers_transaction(
    tmp_path, monkeypatch
):
    await setup_test_database(tmp_path, monkeypatch)

    result = await check_refund_eligibility(
        customer_id=2,
        transaction_id=1,
        as_of=date(2026, 11, 23),
    )

    assert result["eligible"] is False
    assert result["reason"] == "Transaction not found for this customer"