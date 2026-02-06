from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db import SessionLocal
from app import crud
from app.keyboards import ikb_staff_menu

router = Router()

@router.callback_query(F.data == "st:menu")
async def staff_menu(call: CallbackQuery):
    await call.answer()
    tg_id = call.from_user.id

    async with SessionLocal() as session:
        user = await crud.get_user(session, tg_id)

    can_waste = bool(user and user.role == "warehouse")
    await call.message.edit_text("🔧 Xodim menyu:", reply_markup=ikb_staff_menu(can_waste=can_waste))
