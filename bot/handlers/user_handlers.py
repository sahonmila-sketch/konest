from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from core.config import settings
from core.database import AsyncSessionLocal
from core.services.db_service import ConcertService, RowService, UserService
from bot.keyboards.main_kb import (
    get_main_menu_kb, 
    get_admin_menu_kb, 
    get_concerts_kb, 
    get_rows_kb, 
    get_seats_kb,
    get_cancel_kb
)
from sqlalchemy import select
from core.models import Seat, Row, Concert
import contextlib

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    async with AsyncSessionLocal() as session:
        await UserService.register(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
    
    welcome_text = "✨ <b>Xush kelibsiz!</b>\nKonsert bilet tizimiga xush kelibsiz!\n\nPastdagi menyudan foydalaning:"
    if message.from_user.id in settings.admin_list:
        await message.answer(f"{welcome_text}\n\n🛠 <b>Siz Admin sifatida kirgansiz.</b>", parse_mode="HTML", reply_markup=get_admin_menu_kb())
    else:
        await message.answer(welcome_text, parse_mode="HTML", reply_markup=get_main_menu_kb())

@router.callback_query(F.data == "main_menu")
async def back_to_main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("✨ Konsert bilet tizimi menyusi:", reply_markup=get_main_menu_kb())

# ─── Konsert Haqida (User) ───────────────────────────────────────────
@router.callback_query(F.data == "user_concerts_info")
async def user_concerts_info(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        concerts = await ConcertService.get_all_concerts(session)
        if not concerts:
            return await callback.answer("⚠️ Hozircha konsertlar yo'q.", show_alert=True)
        
        text = "🎵 <b>Mavjud konsertlar:</b>\nTanlang va batafsil ma'lumot oling:"
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_concerts_kb(concerts))

@router.callback_query(F.data.startswith("concert_"))
async def concert_flow(callback: CallbackQuery, state: FSMContext):
    c_id = int(callback.data.split("_")[1])
    async with AsyncSessionLocal() as session:
        concert = await session.get(Concert, c_id)
        # Agar foydalanuvchi "Bilet sotib olish" jarayonida bo'lsa, qatorlarni ko'rsatamiz
        # Aks holda faqat ma'lumot ko'rsatamiz.
        # Buning uchun state-dan foydalanamiz yoki callback-larni ajratamiz.
        # Hozircha oddiyroq: qatorlarni ko'rsatamiz.
        
        rows = await RowService.get_rows_by_concert(session, c_id)
        text = (
            f"🎭 <b>{concert.title}</b>\n"
            f"📅 Sana: {concert.date.strftime('%Y-%m-%d %H:%M')}\n\n"
            f"💺 Qatorni tanlang:"
        )
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_rows_kb(rows, c_id))

@router.callback_query(F.data == "user_buy_tickets")
async def user_buy_tickets_start(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        concerts = await ConcertService.get_all_concerts(session)
        if not concerts: return await callback.answer("⚠️ Hozircha konsertlar yo'q.", show_alert=True)
        await callback.message.edit_text("🛒 Qaysi konsert uchun bilet olmoqchisiz?", reply_markup=get_concerts_kb(concerts))

@router.callback_query(F.data.startswith("row_"))
async def user_select_row(callback: CallbackQuery):
    row_id = int(callback.data.split("_")[1])
    async with AsyncSessionLocal() as session:
        row = await session.get(Row, row_id)
        stmt = select(Seat).where(Seat.row_id == row_id).order_by(Seat.seat_number)
        seats = (await session.execute(stmt)).scalars().all()
        text = f"💺 <b>{row.row_number}-qator</b>\nNarxi: <b>{int(row.price):,} so'm</b>\n\nJoyni tanlang (✅ - bo'sh, ❌ - band):"
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_seats_kb(seats, row_id))

@router.callback_query(F.data.startswith("seat_"))
async def user_confirm_booking(callback: CallbackQuery):
    seat_id = int(callback.data.split("_")[1])
    async with AsyncSessionLocal() as session:
        res = await session.execute(
            select(Seat, Row, Concert)
            .select_from(Seat)
            .join(Row).join(Concert)
            .where(Seat.id == seat_id)
        )
        row_data = res.first()
        if not row_data: return await callback.answer("❌ Xatolik!")
        seat, row, concert = row_data
        
        text = (
            f"📩 <b>Bron qilish so'rovi</b>\n\n"
            f"🎬 Konsert: <b>{concert.title}</b>\n"
            f"💺 Joy: <b>{row.row_number}-qator, {seat.seat_number}-joy</b>\n"
            f"💰 Narxi: <b>{int(row.price):,} so'm</b>\n\n"
            "Ushbu joyni bron qilish va biletni olish uchun admin bilan bog'laning.\n"
            "Admin tasdiqlaganidan so'ng sizga QR bilet yuboriladi.\n\n"
            f"👤 Admin: @admin_username\n"
            f"📞 Telefon: +998901234567"
        )
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_kb("main_menu"))

@router.callback_query(F.data == "booked_seat")
async def booked_seat_info(callback: CallbackQuery):
    await callback.answer("❌ Bu joy allaqachon band qilingan!", show_alert=True)

# ─── Boshqa menyular ─────────────────────────────────────────────────
@router.callback_query(F.data == "user_contact_admin")
async def contact_admin(callback: CallbackQuery):
    text = "📞 <b>Admin bilan bog'lanish:</b>\n\nTelegram: @admin_username\nTelefon: +998901234567"
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_kb("main_menu"))

@router.callback_query(F.data == "user_help")
async def user_help(callback: CallbackQuery):
    text = "❓ <b>Yordam:</b>\n\nBilet qanday olinadi?\n1. Konsertni tanlang.\n2. Qator va joyni tanlang.\n3. Admin bilan bog'lanib to'lov qiling.\n4. QR biletni oling."
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_kb("main_menu"))
