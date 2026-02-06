from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from app.db import SessionLocal
from app import crud
from app.keyboards import ikb_admin_menu, ikb_staff_menu

router = Router()


@router.message(F.text == "🛠 Admin panel")
async def open_admin_panel(message: Message):
    tg_id = message.from_user.id

    async with SessionLocal() as session:
        user = await crud.get_user(session, tg_id)

    if not user or user.role != "admin":
        can_waste = bool(user and user.role == "warehouse")
        await message.answer("⛔ Siz admin emassiz.")
        return await message.answer("🔧 Xodim menyu:", reply_markup=ikb_staff_menu(can_waste=can_waste))

    await message.answer("🛠 Admin panel:", reply_markup=ikb_admin_menu())


@router.callback_query(F.data == "adm:menu")
async def back_to_admin_menu(call: CallbackQuery):
    await call.answer()

    tg_id = call.from_user.id
    async with SessionLocal() as session:
        user = await crud.get_user(session, tg_id)

    if not user or user.role != "admin":
        can_waste = bool(user and user.role == "warehouse")
        return await call.message.edit_text(
            "⛔ Siz admin emassiz.\n🔧 Xodim menyu:",
            reply_markup=ikb_staff_menu(can_waste=can_waste)
        )

    await call.message.edit_text("🛠 Admin panel:", reply_markup=ikb_admin_menu())
