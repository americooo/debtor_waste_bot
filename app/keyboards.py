from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)

# =========================
# Reply keyboards (faqat start/home uchun)
# =========================

def kb_admin_home():
    """Admin uchun faqat bitta tugma: Admin panel"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🛠 Admin panel")]],
        resize_keyboard=True
    )

def kb_staff_home():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔧 Menyu")]],
        resize_keyboard=True
    )


def kb_back():
    """Agar siz text-based orqaga qaytishni qoldirmoqchi bo'lsangiz"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="⬅️ Orqaga")]],
        resize_keyboard=True
    )

# =========================
# Inline keyboards (asosiy menyular)
# =========================

def ikb_admin_menu():
    """Admin panel ichidagi hamma tugmalar INLINE"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Mijoz qo‘shish", callback_data="adm:add_customer")],
        [InlineKeyboardButton(text="🧾 Qarz qo‘shish", callback_data="adm:add_debt")],
        [InlineKeyboardButton(text="🧱 Mahsulotlar", callback_data="adm:products")],
        [InlineKeyboardButton(text="🗑 Otxod kiritish", callback_data="adm:add_waste")],
        [InlineKeyboardButton(text="📊 Hisobot", callback_data="adm:reports")],
        [InlineKeyboardButton(text="👤 Xodimlar", callback_data="adm:staff")],
    ])

def ikb_cancel_to_admin():
    """Har qanday jarayonda bekor qilish -> admin menu ga qaytaradi"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Bekor qilish", callback_data="adm:menu")]
    ])

# =========================
# Mahsulotlar bo‘limi (INLINE)
# =========================

def kb_products_menu():
    """Mahsulotlar bo‘limi menyusi (INLINE)"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Mahsulot qo‘shish", callback_data="prd:add")],
        [InlineKeyboardButton(text="📃 Mahsulotlar ro‘yxati", callback_data="prd:list")],
        [InlineKeyboardButton(text="⬅️ Admin menu", callback_data="adm:menu")],
    ])

def ikb_units():
    """Birlik tanlash (INLINE)"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📦 dona", callback_data="unit:dona"),
            InlineKeyboardButton(text="📏 metr", callback_data="unit:metr"),
            InlineKeyboardButton(text="⚖️ kg", callback_data="unit:kg"),
        ],
        [InlineKeyboardButton(text="⬅️ Bekor qilish", callback_data="adm:menu")]
    ])

# =========================
# Otxod sabablari (INLINE)
# =========================

def ikb_waste_reasons():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💥 singan", callback_data="wreason:singan")],
        [InlineKeyboardButton(text="✂️ kesimdan ortdi", callback_data="wreason:kesimdan_ortdi")],
        [InlineKeyboardButton(text="🚫 yaroqsiz", callback_data="wreason:yaroqsiz")],
        [InlineKeyboardButton(text="↩️ qaytgan", callback_data="wreason:qaytgan")],
        [InlineKeyboardButton(text="⬅️ Bekor qilish", callback_data="adm:menu")]
    ])

def ikb_staff_menu(can_waste: bool = False):
    keyboard = [
        [InlineKeyboardButton(text="🧾 Qarz qo‘shish", callback_data="st:add_debt")],
        [InlineKeyboardButton(text="📊 Hisobot", callback_data="st:reports")],
    ]

    if can_waste:
        keyboard.insert(
            1,
            [InlineKeyboardButton(text="🗑 Otxod kiritish", callback_data="st:add_waste")]
        )

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def ikb_back_to_staff():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Xodim menu", callback_data="st:menu")]
    ])
