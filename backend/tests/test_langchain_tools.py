import pytest

from app.tools.langchain_tools import (
    lookup_customer_account,
    check_refund,
    refund_transaction,
)


def test_tools_have_names_and_descriptions():
    assert lookup_customer_account.name == "lookup_customer_account"
    assert check_refund.name == "check_refund"
    assert refund_transaction.name == "refund_transaction"

    assert lookup_customer_account.description
    assert check_refund.description
    assert refund_transaction.description


@pytest.mark.asyncio
async def test_account_tool_invocation():
    result = await lookup_customer_account.ainvoke({"customer_id": 1})

    assert result["found"] is True
    assert result["customer"]["name"] == "Alex Morgan"


@pytest.mark.asyncio
async def test_refund_eligibility_tool_invocation():
    result = await check_refund.ainvoke({
        "customer_id": 1,
        "transaction_id": 1,
    })

    assert "eligible" in result


@pytest.mark.asyncio
async def test_refund_tool_invocation_rejects_failed_transaction():
    result = await refund_transaction.ainvoke({
        "customer_id": 1,
        "transaction_id": 2,
    })

    assert result["processed"] is False