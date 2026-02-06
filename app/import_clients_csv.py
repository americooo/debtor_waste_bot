import asyncio
import pandas as pd
from decimal import Decimal

from app.db import SessionLocal, engine
from app.models import Base
from app import crud
from app.utils import normalize_phone

CSV_PATH_DEFAULT = "clients_demo_500.csv"

async def ensure_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def run_import(csv_path: str):
    df = pd.read_csv(csv_path)

    required = {"full_name", "phone", "address", "bottle_count", "is_debtor", "debt_uzs"}
    missing = required - set(df.columns)
    if missing:
        raise RuntimeError(f"CSV ustunlari yetishmayapti: {missing}")

    inserted_customers = 0
    skipped_customers = 0
    inserted_debts = 0
    bad_rows = 0

    async with SessionLocal() as session:
        # created_by uchun: admin user bo'lmasa, tg_id=0 bilan service user yaratamiz
        # (Keyin xohlasangiz ADMIN_TG_ID bilan almashtiramiz)
        service_user = await crud.get_or_create_user(session, tg_id=0, name="CSV Import", role="admin")

        for i, row in df.iterrows():
            try:
                name = str(row["full_name"]).strip()
                phone_raw = str(row["phone"]).strip()
                address = str(row["address"]).strip() if not pd.isna(row["address"]) else ""
                bottle = int(row["bottle_count"]) if not pd.isna(row["bottle_count"]) else 0
                debt_uzs = Decimal(str(row["debt_uzs"])).quantize(Decimal("0.01"))

                # telefonni +998XXXXXXXXX formatga keltiramiz
                phone = normalize_phone(phone_raw)

                # note ichiga address + bottle_count qo'shamiz
                note_parts = []
                if address:
                    note_parts.append(f"Manzil: {address}")
                if bottle:
                    note_parts.append(f"Idish: {bottle}")
                note = " | ".join(note_parts)

                # mijoz bor-yo'qligini tekshiramiz (phone unique)
                existing = await crud.find_customer_by_phone(session, phone)
                if existing:
                    skipped_customers += 1
                    customer_id = existing.id
                else:
                    c = await crud.create_customer(session, name=name, phone=phone, note=note)
                    inserted_customers += 1
                    customer_id = c.id

                # qarz bo'lsa debts ga yozamiz
                if debt_uzs > 0:
                    await crud.add_debt(
                        session,
                        customer_id=customer_id,
                        amount=debt_uzs,
                        note="CSV import qarz",
                        created_by=service_user.id
                    )
                    inserted_debts += 1

            except Exception:
                bad_rows += 1
                continue

    print("✅ Import tugadi")
    print(f"👤 Yangi mijozlar: {inserted_customers}")
    print(f"⏭ O‘tkazib yuborilgan (bor edi): {skipped_customers}")
    print(f"🧾 Kiritilgan qarzlar: {inserted_debts}")
    print(f"⚠️ Xato qatolar: {bad_rows}")

async def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default=CSV_PATH_DEFAULT, help="CSV file path")
    args = parser.parse_args()

    await ensure_tables()
    await run_import(args.csv)

if __name__ == "__main__":
    asyncio.run(main())
