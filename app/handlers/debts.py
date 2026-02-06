from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from app.states import AddDebt
from app.keyboards import ikb_cancel_to_admin, ikb_admin_menu
from app.db import SessionLocal
from app import crud
from app.utils import parse_money, normalize_phone, format_money

router = Router()

@router.callback_query(F.data == "st:add_debt")
async def staff_add_debt(call: CallbackQuery, state: FSMContext):
    await debt_start(call, state)


@router.callback_query(F.data == "adm:add_debt")
async def debt_start(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.set_state(AddDebt.phone)
    await call.message.edit_text(
        "Mijoz telefonini kiriting (masalan: +998901234567 yoki 901234567):",
        reply_markup=ikb_cancel_to_admin()
    )


@router.message(AddDebt.phone)
async def debt_phone(message: Message, state: FSMContext):
    try:
        phone = normalize_phone(message.text)
    except ValueError as e:
        return await message.answer(f"❌ {e}\nQayta kiriting:")

    await state.update_data(phone=phone)
    await state.set_state(AddDebt.amount)
    await message.answer(
        "Qarz summasi kiriting (masalan: 20000 yoki 20000.50):",
        reply_markup=ikb_cancel_to_admin()
    )


@router.message(AddDebt.amount)
async def debt_amount(message: Message, state: FSMContext):
    try:
        amount = parse_money(message.text)
    except ValueError as e:
        return await message.answer(f"❌ {e}\nQayta kiriting:")

    await state.update_data(amount=str(amount))
    await state.set_state(AddDebt.note)
    await message.answer(
        "Izoh (nima oldi?) (ixtiyoriy). Bo‘sh bo‘lsa '-' yozing:",
        reply_markup=ikb_cancel_to_admin()
    )


@router.message(AddDebt.note)
async def debt_note(message: Message, state: FSMContext):
    data = await state.get_data()
    phone = data["phone"]
    note = "" if message.text.strip() == "-" else message.text.strip()
    tg_id = message.from_user.id

    async with SessionLocal() as session:
        # user borligini tekshiramiz
        user = await crud.get_user(session, tg_id)
        if not user:
            user = await crud.get_or_create_user(session, tg_id, message.from_user.full_name, role="seller")

        customer = await crud.find_customer_by_phone(session, phone)
        if not customer:
            await state.clear()
            return await message.answer(
                "❌ Bu telefon bilan mijoz topilmadi.\nAvval ➕ Mijoz qo‘shish qiling.",
                reply_markup=ikb_admin_menu()
            )

        from decimal import Decimal
        await crud.add_debt(
            session,
            customer_id=customer.id,
            amount=Decimal(data["amount"]),
            note=note,
            created_by=user.id
        )
        bal = await crud.customer_balance(session, customer.id)

    await state.clear()
    await message.answer(
        f"✅ Qarz yozildi.\n📞 {phone}\n💰 Balans: {format_money(bal)}",
        reply_markup=ikb_admin_menu()
    )
