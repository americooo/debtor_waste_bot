import csv
from pathlib import Path
from app.db import SessionLocal
from app import crud

SEED_FILE = Path("products_seed.csv")  # project root

async def seed_products_if_empty():
    if not SEED_FILE.exists():
        return

    async with SessionLocal() as session:
        existing = await crud.list_products(session)
        if existing:
            return  # allaqachon bor

        with SEED_FILE.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = (row.get("name") or "").strip()
                unit = (row.get("unit") or "").strip()
                if not name or unit not in ("dona", "metr", "kg"):
                    continue
                try:
                    await crud.create_product(session, name=name, unit=unit)
                except Exception:
                    pass  # duplicate bo‘lsa skip
