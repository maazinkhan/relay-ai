from app.database.connection import get_db


async def get_customer_account(customer_id: int):
    """Retrieve subscription and transaction history for one customer."""

    async for db in get_db():

        # Confirm that the customer exists.
        cursor = await db.execute(
            """
            SELECT id, name, email, account_status
            FROM customers
            WHERE id = ?
            """,
            (customer_id,),
        )
        customer = await cursor.fetchone()

        if not customer:
            return {
                "found": False,
                "reason": "Customer not found",
            }

        # Retrieve the customer's subscription.
        cursor = await db.execute(
            """
            SELECT plan, status, start_date
            FROM subscriptions
            WHERE customer_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (customer_id,),
        )
        subscription = await cursor.fetchone()

        # Retrieve only this customer's transactions.
        cursor = await db.execute(
            """
            SELECT id, amount, status, created_at
            FROM transactions
            WHERE customer_id = ?
            ORDER BY created_at DESC
            """,
            (customer_id,),
        )
        transactions = await cursor.fetchall()

        return {
            "found": True,
            "customer": {
                "id": customer["id"],
                "name": customer["name"],
                "email": customer["email"],
                "account_status": customer["account_status"],
            },
            "subscription": dict(subscription) if subscription else None,
            "transactions": [dict(row) for row in transactions],
        }