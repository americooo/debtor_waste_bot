from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from app.states import AddCustomer
from app.keyboards import ikb_cancel_to_admin, ikb_admin_menu
from app.db import SessionLocal
from app import crud
from app.utils import normalize_phone

router = Router()


@router.callback_query(F.data == "adm:add_customer")
async def add_customer_start(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.set_state(AddCustomer.name)
    await call.message.edit_text(
        "Mijoz ismini kiriting:",
        reply_markup=ikb_cancel_to_admin()
    )


@router.message(AddCustomer.name)
async def add_customer_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2:
        return await message.answer("❌ Ism juda qisqa. Qayta kiriting:")

    await state.update_data(name=name)
    await state.set_state(AddCustomer.phone)
    await message.answer(
        "Telefon raqam kiriting (masalan: +998901234567 yoki 901234567):",
        reply_markup=ikb_cancel_to_admin()
    )


@router.message(AddCustomer.phone)
async def add_customer_phone(message: Message, state: FSMContext):
    try:
        phone = normalize_phone(message.text)
    except ValueError as e:
        return await message.answer(f"❌ {e}\nQayta kiriting:")

    await state.update_data(phone=phone)
    await state.set_state(AddCustomer.note)
    await message.answer(
        "Manzil/izoh (ixtiyoriy). Bo‘sh qoldirish uchun '-' yozing:",
        reply_markup=ikb_cancel_to_admin()
    )


@router.message(AddCustomer.note)
async def add_customer_note(message: Message, state: FSMContext):
    data = await state.get_data()
    note = "" if message.text.strip() == "-" else message.text.strip()

    async with SessionLocal() as session:
        existing = await crud.find_customer_by_phone(session, data["phone"])
        if existing:
            await state.clear()
            return await message.answer(
                "❌ Bu telefon bilan mijoz bor.\nAdmin menuga qayting.",
                reply_markup=ikb_admin_menu()
            )

        c = await crud.create_customer(
            session,
            name=data["name"],
            phone=data["phone"],
            note=note
        )

    await state.clear()
    await message.answer(
        f"✅ Mijoz qo‘shildi: #{c.id} {c.name} ({c.phone})",
        reply_markup=ikb_admin_menu()
    )
