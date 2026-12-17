import pytest

import app.database.connection as connection_module
import app.database.init_db as init_db_module
import app.database.seed as seed_module

from app.tools.transaction_tools import get_customer_account


async def setup_test_database(tmp_path, monkeypatch):
    db_path = tmp_path / "transaction_tools_test.db"

    monkeypatch.setattr(connection_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(init_db_module, "DATABASE_PATH", db_path)
    monkeypatch.setattr(seed_module, "DATABASE_PATH", db_path)

    await init_db_module.init_db()
    await seed_module.seed_database()


@pytest.mark.asyncio
async def test_get_customer_account_returns_subscription_and_transactions(
    tmp_path, monkeypatch
):
    await setup_test_database(tmp_path, monkeypatch)

    result = await get_customer_account(1)

    assert result["found"] is True
    assert result["customer"]["name"] == "Alex Morgan"
    assert result["subscription"]["plan"] == "Pro"
    assert len(result["transactions"]) == 2


@pytest.mark.asyncio
async def test_get_customer_account_only_returns_own_transactions(
    tmp_path, monkeypatch
):
    await setup_test_database(tmp_path, monkeypatch)

    result = await get_customer_account(2)

    assert result["found"] is True
    assert result["customer"]["name"] == "Sarah Chen"
    assert len(result["transactions"]) == 1
    assert result["transactions"][0]["amount"] == 19.99


@pytest.mark.asyncio
async def test_get_customer_account_rejects_unknown_customer(
    tmp_path, monkeypatch
):
    await setup_test_database(tmp_path, monkeypatch)

    result = await get_customer_account(999)

    assert result["found"] is False
    assert result["reason"] == "Customer not found"