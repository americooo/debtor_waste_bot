from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

from app.states import AddProduct
from app.db import SessionLocal
from app import crud
from app.keyboards import kb_products_menu, ikb_units, ikb_cancel_to_admin, ikb_admin_menu

router = Router()


@router.callback_query(F.data == "adm:products")
async def products_menu(call: CallbackQuery):
    await call.answer()
    await call.message.edit_text("Mahsulotlar bo‘limi:", reply_markup=kb_products_menu())


# ✅ Inline: "➕ Mahsulot qo‘shish"
@router.callback_query(F.data == "prd:add")
async def product_add_start(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.set_state(AddProduct.name)
    await call.message.edit_text("Mahsulot nomini kiriting:", reply_markup=ikb_cancel_to_admin())


@router.message(AddProduct.name)
async def product_add_name(message: Message, state: FSMContext):
    name = (message.text or "").strip()
    if len(name) < 2:
        return await message.answer("❌ Mahsulot nomi juda qisqa. Qayta kiriting:")

    await state.update_data(name=name)
    await state.set_state(AddProduct.unit)

    await message.answer("Birlikni tanlang:", reply_markup=ikb_units())


# ✅ Inline: birlik tanlandi (dona/metr/kg)
@router.callback_query(AddProduct.unit, F.data.startswith("unit:"))
async def product_unit_cb(call: CallbackQuery, state: FSMContext):
    await call.answer()
    unit = call.data.split(":", 1)[1]
    data = await state.get_data()

    async with SessionLocal() as session:
        try:
            p = await crud.create_product(session, name=data["name"], unit=unit)
        except Exception:
            await state.clear()
            return await call.message.answer("❌ Bunday mahsulot bor (nomi unique). Boshqa nom kiriting.")

    await state.clear()
    await call.message.answer(f"✅ Mahsulot qo‘shildi: {p.name} ({p.unit})")
    await call.message.answer("Mahsulotlar bo‘limi:", reply_markup=kb_products_menu())


# ✅ Inline: "📃 Mahsulotlar ro‘yxati"
@router.callback_query(F.data == "prd:list")
async def product_list(call: CallbackQuery):
    await call.answer()
    async with SessionLocal() as session:
        products = await crud.list_products(session)

    if not products:
        return await call.message.edit_text(
            "Hali mahsulot yo‘q.",
            reply_markup=kb_products_menu()
        )

    text = "📃 Mahsulotlar:\n" + "\n".join([f"#{p.id} — {p.name} ({p.unit})" for p in products])
    await call.message.edit_text(text, reply_markup=kb_products_menu())


# ✅ Inline: "⬅️ Admin menu"
@router.callback_query(F.data == "adm:menu")
async def back_admin_menu(call: CallbackQuery):
    await call.answer()
    await call.message.edit_text("Admin panel:", reply_markup=ikb_admin_menu())
