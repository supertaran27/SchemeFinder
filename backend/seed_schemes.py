import asyncio

from app.db import db
from app.seed import seed_database


async def main() -> None:
    await db.connect()
    inserted = await seed_database(force=True)
    print(f"Seeded {inserted} prototype demo schemes.")
    await db.close()


if __name__ == "__main__":
    asyncio.run(main())
