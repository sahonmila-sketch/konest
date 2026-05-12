from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_admin_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="🎭 Konsert haqida", callback_data="admin_concerts")
    builder.button(text="🎫 Bilet kiritish", callback_data="admin_add_tickets")
    builder.button(text="🎟 Bilet sotish", callback_data="admin_manual_sell")
    builder.button(text="📊 Statistika", callback_data="admin_stats")
    builder.button(text="⚙️ Sozlamalar", callback_data="admin_settings")
    builder.adjust(2)
    return builder.as_markup()

def get_main_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="🎭 Konsert haqida", callback_data="user_concerts_info")
    builder.button(text="🎫 Bilet sotib olish", callback_data="user_buy_tickets")
    builder.button(text="👤 Admin bilan bog'lanish", callback_data="user_contact_admin")
    builder.button(text="❓ Yordam", callback_data="user_help")
    builder.adjust(2)
    return builder.as_markup()

def get_cancel_kb(back_callback="admin_menu"):
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Orqaga", callback_data=back_callback)
    builder.button(text="❌ Bekor qilish", callback_data="admin_menu")
    builder.adjust(2)
    return builder.as_markup()

def get_concerts_kb(concerts):
    builder = InlineKeyboardBuilder()
    for concert in concerts:
        builder.button(text=f"🎵 {concert.title}", callback_data=f"concert_{concert.id}")
    builder.button(text="🔙 Orqaga", callback_data="main_menu")
    builder.adjust(1)
    return builder.as_markup()

def get_rows_kb(rows, concert_id):
    builder = InlineKeyboardBuilder()
    for row in rows:
        builder.button(
            text=f"💺 {row.row_number}-qator | {int(row.price):,} so'm",
            callback_data=f"row_{row.id}"
        )
    builder.button(text="🔙 Orqaga", callback_data="user_buy_tickets")
    builder.adjust(1)
    return builder.as_markup()

def get_seats_kb(seats, row_id):
    builder = InlineKeyboardBuilder()
    for seat in seats:
        if not seat.is_booked:
            builder.button(text=f"✅ {seat.seat_number}", callback_data=f"seat_{seat.id}")
        else:
            builder.button(text=f"❌ {seat.seat_number}", callback_data="booked_seat")
    builder.button(text="🔙 Orqaga", callback_data="user_buy_tickets")
    builder.adjust(5)
    return builder.as_markup()

# --- Admin Manual Sotish uchun Keyboardlar ---
def get_admin_sell_concerts_kb(concerts):
    builder = InlineKeyboardBuilder()
    for concert in concerts:
        builder.button(text=f"🎵 {concert.title}", callback_data=f"asell_c_{concert.id}")
    builder.button(text="🔙 Orqaga", callback_data="admin_menu")
    builder.adjust(1)
    return builder.as_markup()

def get_admin_sell_rows_kb(rows, concert_id):
    builder = InlineKeyboardBuilder()
    for row in rows:
        builder.button(
            text=f"💺 {row.row_number}-qator | {int(row.price):,} so'm",
            callback_data=f"asell_r_{row.id}"
        )
    builder.button(text="🔙 Orqaga", callback_data="admin_manual_sell")
    builder.adjust(1)
    return builder.as_markup()

def get_admin_sell_seats_kb(seats, row_id):
    builder = InlineKeyboardBuilder()
    for seat in seats:
        if not seat.is_booked:
            builder.button(text=f"✅ {seat.seat_number}", callback_data=f"asell_s_{seat.id}")
        else:
            builder.button(text=f"❌ {seat.seat_number}", callback_data="booked_seat")
    builder.button(text="🔙 Orqaga", callback_data="admin_manual_sell")
    builder.adjust(5)
    return builder.as_markup()
