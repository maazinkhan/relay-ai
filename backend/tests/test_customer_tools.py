import aiosqlite
import pytest

import app.database.connection as connection_module
import app.database.init_db as init_db_module
import app.database.seed as seed_module

from app.tools.customer_tools import verify_customer


async def setup_test_database(tmp_path, monkeypatch):
    db_path = tmp_path / "customer_tools_test.db"

    # Make all database modules use the isolated test database.
    monkeypatch.setattr(connection_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(init_db_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(seed_module, "DATABASE_PATH", db_path)

    await init_db_module.init_db()
    await seed_module.seed_database()

    return db_path


@pytest.mark.asyncio
async def test_verify_customer_successfully(tmp_path, monkeypatch):
    await setup_test_database(tmp_path, monkeypatch)

    result = await verify_customer("alex@cloudpulse.com", "123456")

    assert result["verified"] is True
    assert result["customer_id"] == 1
    assert result["customer_name"] == "Alex Morgan"


@pytest.mark.asyncio
async def test_verify_customer_rejects_incorrect_code(tmp_path, monkeypatch):
    await setup_test_database(tmp_path, monkeypatch)

    result = await verify_customer("sarah@cloudpulse.com", "999999")

    assert result["verified"] is False
    assert result["reason"] == "Invalid verification code"


@pytest.mark.asyncio
async def test_verify_customer_rejects_reused_code(tmp_path, monkeypatch):
    await setup_test_database(tmp_path, monkeypatch)

    await verify_customer("alex@cloudpulse.com", "123456")

    result = await verify_customer("alex@cloudpulse.com", "123456")

    assert result["verified"] is False
    assert result["reason"] == "Verification code already used"


@pytest.mark.asyncio
async def test_verify_customer_rejects_expired_code(tmp_path, monkeypatch):
    db_path = await setup_test_database(tmp_path, monkeypatch)

    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            """
            UPDATE verification_codes
            SET expires_at = '2025-01-01T00:00:00'
            WHERE code = '345678'
            """
        )
        await db.commit()

    result = await verify_customer("james@cloudpulse.com", "345678")

    assert result["verified"] is False
    assert result["reason"] == "Verification code expired"


@pytest.mark.asyncio
async def test_verify_customer_rejects_unknown_customer(tmp_path, monkeypatch):
    await setup_test_database(tmp_path, monkeypatch)

    result = await verify_customer("unknown@cloudpulse.com", "123456")

    assert result["verified"] is False
    assert result["reason"] == "Customer or verification code not found"