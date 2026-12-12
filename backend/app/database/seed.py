
import aiosqlite

from app.database.connection import DATABASE_PATH


async def seed_database():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON")

        customers = [
            ("Alex Morgan", "alex@cloudpulse.com", "active"),
            ("Sarah Chen", "sarah@cloudpulse.com", "active"),
            ("James Wilson", "james@cloudpulse.com", "suspended"),
        ]

        await db.executemany(
            """
            INSERT OR IGNORE INTO customers
            (name, email, account_status)
            VALUES (?, ?, ?)
            """,
            customers,
        )

        subscriptions = [
            ("alex@cloudpulse.com", "Pro", "active", "2026-01-15"),
            ("sarah@cloudpulse.com", "Starter", "active", "2026-03-10"),
            ("james@cloudpulse.com", "Pro", "cancelled", "2025-11-20"),
        ]

        for email, plan, status, start_date in subscriptions:
            cursor = await db.execute(
                "SELECT id FROM customers WHERE email = ?",
                (email,),
            )
            customer = await cursor.fetchone()
            customer_id = customer[0]

            await db.execute(
                """
                INSERT INTO subscriptions
                (customer_id, plan, status, start_date)
                SELECT ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM subscriptions
                    WHERE customer_id = ?
                    AND plan = ?
                    AND start_date = ?
                )
                """,
                (
                    customer_id, plan, status, start_date,
                    customer_id, plan, start_date,
                ),
            )

        transactions = [
            ("alex@cloudpulse.com", 49.99, "successful", "2026-10-01"),
            ("alex@cloudpulse.com", 49.99, "failed", "2026-11-01"),
            ("sarah@cloudpulse.com", 19.99, "successful", "2026-10-05"),
            ("james@cloudpulse.com", 49.99, "successful", "2026-09-20"),
        ]

        for email, amount, status, created_at in transactions:
            cursor = await db.execute(
                "SELECT id FROM customers WHERE email = ?",
                (email,),
            )
            customer = await cursor.fetchone()
            customer_id = customer[0]

            await db.execute(
                """
                INSERT INTO transactions
                (customer_id, amount, status, created_at)
                SELECT ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM transactions
                    WHERE customer_id = ?
                    AND amount = ?
                    AND status = ?
                    AND created_at = ?
                )
                """,
                (
                    customer_id, amount, status, created_at,
                    customer_id, amount, status, created_at,
                ),
            )

        verification_codes = [
            ("alex@cloudpulse.com", "123456", "2027-01-01T00:00:00"),
            ("sarah@cloudpulse.com", "234567", "2027-01-01T00:00:00"),
            ("james@cloudpulse.com", "345678", "2027-01-01T00:00:00"),
        ]

        for email, code, expires_at in verification_codes:
            cursor = await db.execute(
                "SELECT id FROM customers WHERE email = ?",
                (email,),
            )
            customer = await cursor.fetchone()
            customer_id = customer[0]

            await db.execute(
                """
                INSERT INTO verification_codes
                (customer_id, code, expires_at)
                SELECT ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM verification_codes
                    WHERE customer_id = ? AND code = ?
                )
                """,
                (customer_id, code, expires_at, customer_id, code),
            )

        await db.commit()

