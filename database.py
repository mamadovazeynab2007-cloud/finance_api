import aiosqlite
from schemas import RecordCreate

DB_NAME = "finance.db"


async def init_db() -> None:
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                type TEXT NOT NULL,
                date TEXT NOT NULL,
                category TEXT NOT NULL
            )
            """
        )
        await db.commit()


async def create_record(record: RecordCreate) -> dict:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            """
            INSERT INTO records (title, amount, type, date, category)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                record.title,
                record.amount,
                record.type,
                record.date.isoformat(),
                record.category,
            ),
        )
        await db.commit()
        return {
            "id": cursor.lastrowid,
            "title": record.title,
            "amount": record.amount,
            "type": record.type,
            "date": record.date,
            "category": record.category,
        }


async def get_all_records() -> list[dict]:
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM records ORDER BY id ASC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_record_by_id(record_id: int) -> dict | None:
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM records WHERE id = ?",
            (record_id,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def delete_record(record_id: int) -> bool:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "DELETE FROM records WHERE id = ?",
            (record_id,),
        )
        await db.commit()
        return cursor.rowcount > 0