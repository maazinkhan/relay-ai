from datetime import datetime, timezone

from app.database.connection import get_db


async def verify_customer(email: str, code: str):
    async for db in get_db():

        cursor = await db.execute(
            """
            SELECT
                customers.id AS customer_id,
                customers.name,
                customers.account_status,
                verification_codes.id AS verification_id,
                verification_codes.code,
                verification_codes.expires_at,
                verification_codes.is_used
            FROM customers
            JOIN verification_codes
                ON customers.id = verification_codes.customer_id
            WHERE customers.email = ?
            ORDER BY verification_codes.id DESC
            LIMIT 1
            """,
            (email,),
        )

        customer = await cursor.fetchone()

        if not customer:
            return {
                "verified": False,
                "reason": "Customer or verification code not found",
            }

        if customer["code"] != code:
            return {
                "verified": False,
                "reason": "Invalid verification code",
            }

        if customer["is_used"]:
            return {
                "verified": False,
                "reason": "Verification code already used",
            }

        expires_at = datetime.fromisoformat(customer["expires_at"])
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= datetime.now(timezone.utc):
            return {
                "verified": False,
                "reason": "Verification code expired",
            }

        await db.execute(
            """
            UPDATE verification_codes
            SET is_used = 1
            WHERE id = ? AND is_used = 0
            """,
            (customer["verification_id"],),
        )

        await db.commit()

        return {
            "verified": True,
            "customer_id": customer["customer_id"],
            "customer_name": customer["name"],
            "account_status": customer["account_status"],
        }