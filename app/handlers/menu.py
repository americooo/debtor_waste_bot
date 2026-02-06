from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from app.keyboards import kb_admin_home, ikb_admin_menu

router = Router()

@router.message(F.text == "🛠 Admin panel")
async def open_admin_panel(message: Message):
    await message.answer("🛠 Admin panel:", reply_markup=ikb_admin_menu())

@router.callback_query(F.data == "adm:menu")
async def back_to_admin_menu(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.answer()
    # xabarni yangilab menyuni inline ko‘rsatamiz
    try:
        await call.message.edit_text("🛠 Admin panel:", reply_markup=ikb_admin_menu())
    except:
        await call.message.answer("🛠 Admin panel:", reply_markup=ikb_admin_menu())
