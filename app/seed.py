import csv
from pathlib import Path

from app import crud
from app.db import SessionLocal


ALLOWED_UNITS = {"dona", "metr", "kg"}

async def seed_products_from_csv(csv_path: str = "products_seed.csv") -> int:
    path = Path(csv_path)
    if not path.exists():
        return 0

    async with SessionLocal() as session:
        # DBda mahsulotlar bo‘lsa, qayta seed qilmaymiz
        existing = await crud.list_products(session)
        if existing:
            return 0

        created = 0
        with path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = (row.get("name") or "").strip()
                unit = (row.get("unit") or "").strip().lower()

                if not name or unit not in ALLOWED_UNITS:
                    continue

                try:
                    await crud.create_product(session, name=name, unit=unit)
                    created += 1
                except Exception:
                    # unique bo‘lsa skip
                    pass

        return created
