from datetime import date, datetime, timezone

from app.database.connection import get_db


async def check_refund_eligibility(
    customer_id: int,
    transaction_id: int,
    as_of: date | None = None,
):
    """Check whether a customer's transaction qualifies for a refund."""

    async for db in get_db():

        cursor = await db.execute(
            """
            SELECT id, customer_id, amount, status, created_at
            FROM transactions
            WHERE id = ? AND customer_id = ?
            """,
            (transaction_id, customer_id),
        )
        transaction = await cursor.fetchone()

        if not transaction:
            return {
                "eligible": False,
                "reason": "Transaction not found for this customer",
            }

        status = transaction["status"].lower()

        if status == "refunded":
            return {
                "eligible": False,
                "reason": "Transaction has already been refunded",
            }

        if status != "successful":
            return {
                "eligible": False,
                "reason": "Only successful transactions are eligible for refunds",
            }

        transaction_date = datetime.fromisoformat(
            transaction["created_at"]
        ).date()

        current_date = as_of or datetime.now(timezone.utc).date()
        days_since_transaction = (current_date - transaction_date).days

        if days_since_transaction < 0:
            return {
                "eligible": False,
                "reason": "Transaction date is in the future",
            }

        if days_since_transaction > 14:
            return {
                "eligible": False,
                "reason": "Refund requests must be made within 14 calendar days",
            }

        return {
            "eligible": True,
            "reason": "Transaction qualifies for a refund",
            "transaction_id": transaction["id"],
            "amount": transaction["amount"],
            "days_since_transaction": days_since_transaction,
        }


async def process_refund(
    customer_id: int,
    transaction_id: int,
    as_of: date | None = None,
):
    """Simulate processing a refund for an eligible transaction."""

    # First, check whether the transaction qualifies.
    eligibility = await check_refund_eligibility(
        customer_id=customer_id,
        transaction_id=transaction_id,
        as_of=as_of,
    )

    if not eligibility["eligible"]:
        return {
            "processed": False,
            "reason": eligibility["reason"],
        }

    async for db in get_db():

        # Only update a transaction that is still successful
        # and belongs to this customer.
        cursor = await db.execute(
            """
            UPDATE transactions
            SET status = 'refunded'
            WHERE id = ?
              AND customer_id = ?
              AND status = 'successful'
            """,
            (transaction_id, customer_id),
        )

        if cursor.rowcount != 1:
            await db.rollback()
            return {
                "processed": False,
                "reason": "Transaction is no longer eligible for refund",
            }

        await db.commit()

        return {
            "processed": True,
            "transaction_id": transaction_id,
            "amount": eligibility["amount"],
            "status": "refunded",
            "message": "Refund successfully processed",
        }    