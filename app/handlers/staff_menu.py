from aiogram import Router, F
from aiogram.types import CallbackQuery
import html

from app.db import SessionLocal
from app import crud
from app.keyboards import ikb_admin_menu

router = Router()


@router.callback_query(F.data == "adm:staff")
async def staff_menu(call: CallbackQuery):
    await call.answer()

    async with SessionLocal() as session:
        users = await crud.list_users(session)

    if not users:
        return await call.message.edit_text(
            "👤 Xodimlar yo‘q.",
            reply_markup=ikb_admin_menu()
        )

    lines = ["<b>👤 Xodimlar ro‘yxati:</b>\n"]
    for u in users:
        name = html.escape(u.name or "")
        role = html.escape(u.role or "")
        tg_id = html.escape(str(u.tg_id))

        lines.append(f"• {name} — <code>{role}</code> (tg_id: <code>{tg_id}</code>)")

    text = "\n".join(lines)

    await call.message.edit_text(
        text,
        reply_markup=ikb_admin_menu(),
        parse_mode="HTML"
    )
