from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy import select, func
from datetime import datetime, timedelta, timezone as dt_tz
from decimal import Decimal

from app import crud
from app.db import SessionLocal
from app.models import Debt, Waste, Product
from app.utils import format_money

router = Router()

@router.callback_query(F.data == "st:reports")
async def staff_reports(call: CallbackQuery):
    # call.data ni o'zgartirmaymiz!
    await report(call)

def back_to_admin_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Admin menu", callback_data="adm:menu")]
    ])


def back_to_staff_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Xodim menu", callback_data="st:menu")]
    ])

def bars(value: Decimal, max_value: Decimal, width: int = 14) -> str:
    """ASCII diagramma"""
    if max_value <= 0:
        return "░" * width
    ratio = float(value / max_value)
    filled = int(ratio * width)
    filled = max(0, min(width, filled))
    return "█" * filled + "░" * (width - filled)

def now_utc():
    # created_at timezone=True bo‘lgani uchun UTC bilan ishlaymiz
    return datetime.now(dt_tz.utc)

async def sum_count_debts_since(session, since_dt: datetime):
    q = select(
        func.coalesce(func.sum(Debt.amount), 0),
        func.count(Debt.id)
    ).where(Debt.created_at >= since_dt)
    res = await session.execute(q)
    s, c = res.one()
    return Decimal(str(s)), int(c)

async def sum_count_waste_since(session, since_dt: datetime):
    q = select(
        func.coalesce(func.sum(Waste.qty), 0),
        func.count(Waste.id)
    ).where(Waste.created_at >= since_dt)
    res = await session.execute(q)
    s, c = res.one()
    return Decimal(str(s)), int(c)

@router.callback_query(F.data == "adm:reports")
async def report(call: CallbackQuery):
    await call.answer()

    n = now_utc()
    day = n - timedelta(days=1)
    week = n - timedelta(days=7)
    month = n - timedelta(days=30)

    async with SessionLocal() as session:
        d1, dc1 = await sum_count_debts_since(session, day)
        d7, dc7 = await sum_count_debts_since(session, week)
        d30, dc30 = await sum_count_debts_since(session, month)

        w1, wc1 = await sum_count_waste_since(session, day)
        w7, wc7 = await sum_count_waste_since(session, week)
        w30, wc30 = await sum_count_waste_since(session, month)

        # TOP otxod mahsulotlar (30 kun)
        top_q = (
            select(Product.name, func.coalesce(func.sum(Waste.qty), 0).label("qty"))
            .join(Product, Product.id == Waste.product_id)
            .where(Waste.created_at >= month)
            .group_by(Product.name)
            .order_by(func.sum(Waste.qty).desc())
            .limit(5)
        )
        top_res = await session.execute(top_q)
        top_items = top_res.all()

    # diagram scale uchun maxlar
    max_debt = max(d1, d7, d30)
    max_waste = max(w1, w7, w30)

    text = (
        "📊 *Hisobot (diagramma)*\n\n"
        "🧾 *Qarz (summa / soni)*\n"
        f"Bugun:  `{format_money(d1)}`  ({dc1} ta)  {bars(d1, max_debt)}\n"
        f"Hafta:  `{format_money(d7)}`  ({dc7} ta)  {bars(d7, max_debt)}\n"
        f"Oy:     `{format_money(d30)}` ({dc30} ta) {bars(d30, max_debt)}\n\n"
        "🗑 *Otxod (miqdor / yozuv)*\n"
        f"Bugun:  `{w1}`  ({wc1} ta)  {bars(w1, max_waste)}\n"
        f"Hafta:  `{w7}`  ({wc7} ta)  {bars(w7, max_waste)}\n"
        f"Oy:     `{w30}` ({wc30} ta) {bars(w30, max_waste)}\n\n"
    )

    if top_items:
        text += "🏆 *TOP Otxod (oy bo‘yicha)*\n"
        for name, qty in top_items:
            text += f"• {name}: `{Decimal(str(qty))}`\n"
    else:
        text += "🏆 *TOP Otxod*: Hali ma’lumot yo‘q.\n"
    tg_id = call.from_user.id
    async with SessionLocal() as session:
        user = await crud.get_user(session, tg_id)

    kb = back_to_admin_kb() if (user and user.role == "admin") else back_to_staff_kb()
    await call.message.edit_text(text, reply_markup=kb)
