from langchain.tools import tool

from app.tools.customer_tools import verify_customer
from app.tools.transaction_tools import get_customer_account
from app.tools.refund_tools import (
    check_refund_eligibility,
    process_refund,
)


@tool
async def lookup_customer_account(customer_id: int):
    """
    Retrieve subscription and transaction history for a customer
    who has already been verified by the application.
    """
    return await get_customer_account(customer_id)


@tool
async def check_refund(
    customer_id: int,
    transaction_id: int,
):
    """
    Check whether a customer's transaction qualifies for a refund.
    """
    return await check_refund_eligibility(
        customer_id,
        transaction_id,
    )


@tool
async def refund_transaction(
    customer_id: int,
    transaction_id: int,
):
    """
    Process a refund for an eligible customer transaction.
    """
    return await process_refund(
        customer_id,
        transaction_id,
    )