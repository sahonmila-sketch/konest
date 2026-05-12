from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest
from core.config import settings
from bot.states.common_states import AdminStates
from core.database import AsyncSessionLocal
from core.services.db_service import ConcertService, RowService, TicketService, UserService
from utils.ticket_gen import create_ticket_image
from datetime import datetime
from sqlalchemy import select, func
from core.models import Ticket, TicketStatus, Seat, Row, Concert
from bot.keyboards.main_kb import (
    get_admin_menu_kb, 
    get_cancel_kb, 
    get_admin_sell_concerts_kb, 
    get_admin_sell_rows_kb, 
    get_admin_sell_seats_kb
)
import contextlib

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_list

# ─── Admin Menu (Inline) ─────────────────────────────────────────────
@router.callback_query(F.data == "admin_menu")
async def admin_menu_cb(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
    await state.clear()
    
    text = "🛠 <b>Admin paneli</b>"
    kb = get_admin_menu_kb()
    
    if callback.message.text:
        with contextlib.suppress(TelegramBadRequest):
            await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
    else:
        await callback.message.delete()
        await callback.message.answer(text, parse_mode="HTML", reply_markup=kb)

# ─── Statistika (Inline) ─────────────────────────────────────────────
@router.callback_query(F.data == "admin_stats")
async def admin_stats_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
        
    async with AsyncSessionLocal() as session:
        # Batafsil statistika
        total_tickets = (await session.execute(select(func.count(Ticket.id)))).scalar() or 0
        used_tickets = (await session.execute(select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.USED))).scalar() or 0
        total_seats = (await session.execute(select(func.count(Seat.id)))).scalar() or 0
        booked_seats = (await session.execute(select(func.count(Seat.id)).where(Seat.is_booked == True))).scalar() or 0
        
        text = (
            f"📊 <b>Statistika</b>\n\n"
            f"🪑 Jami joylar: <b>{total_seats}</b>\n"
            f"✅ Band qilingan: <b>{booked_seats}</b>\n"
            f"⚪️ Bo'sh joylar: <b>{total_seats - booked_seats}</b>\n\n"
            f"🎟 Sotilgan biletlar: <b>{total_tickets}</b>\n"
            f"🏁 Ishlatilgan: <b>{used_tickets}</b>\n"
            f"⏳ Aktiv biletlar: <b>{total_tickets - used_tickets}</b>"
        )
        if callback.message.text:
            await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_kb())
        else:
            await callback.message.delete()
            await callback.message.answer(text, parse_mode="HTML", reply_markup=get_cancel_kb())

# ─── Konsert Yaratish (Bosqichma-bosqich) ─────────────────────────────
@router.callback_query(F.data == "admin_concerts")
async def start_concert_creation(callback: CallbackQuery, state: FSMContext):
    text = "🎭 <b>Konsert haqida</b>\n\n1️⃣ Konsert <b>rasmini</b> yuboring (Photo):"
    kb = get_cancel_kb()
    if callback.message.text:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
    else:
        await callback.message.delete()
        await callback.message.answer(text, parse_mode="HTML", reply_markup=kb)
    await state.set_state(AdminStates.waiting_for_concert_image)

@router.message(AdminStates.waiting_for_concert_image, F.photo)
async def process_image(message: Message, state: FSMContext):
    await state.update_data(photo_id=message.photo[-1].file_id)
    await message.answer("2️⃣ Konsert <b>nomini</b> kiriting:", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_concert_title)

@router.message(AdminStates.waiting_for_concert_title)
async def process_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("3️⃣ Konsert <b>tavsifini</b> kiriting:", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_concert_desc)

@router.message(AdminStates.waiting_for_concert_desc)
async def process_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("4️⃣ Konsert <b>yilini</b> kiriting (Masalan: 2024):", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_concert_year)

@router.message(AdminStates.waiting_for_concert_year)
async def process_year(message: Message, state: FSMContext):
    if not message.text.isdigit(): return await message.answer("⚠️ Faqat raqam kiriting:")
    await state.update_data(year=message.text)
    await message.answer("5️⃣ Konsert <b>oyini</b> kiriting (1-12):", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_concert_month)

@router.message(AdminStates.waiting_for_concert_month)
async def process_month(message: Message, state: FSMContext):
    if not message.text.isdigit(): return await message.answer("⚠️ Faqat raqam kiriting:")
    await state.update_data(month=message.text)
    await message.answer("6️⃣ Konsert <b>kunini</b> kiriting (1-31):", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_concert_date)

@router.message(AdminStates.waiting_for_concert_date)
async def process_day(message: Message, state: FSMContext):
    if not message.text.isdigit(): return await message.answer("⚠️ Faqat raqam kiriting:")
    await state.update_data(day=message.text)
    await message.answer("7️⃣ Konsert boshlanish <b>soatini</b> kiriting (Format: 18:30):", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_concert_time)

@router.message(AdminStates.waiting_for_concert_time)
async def process_time_final(message: Message, state: FSMContext):
    data = await state.get_data()
    try:
        dt_str = f"{data['year']}-{data['month']}-{data['day']} {message.text}"
        dt_obj = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
        
        async with AsyncSessionLocal() as session:
            concert = await ConcertService.create_concert(
                session, title=data['title'], description=data['description'], 
                date=dt_obj, image_path=data['photo_id']
            )
            await message.answer(f"✅ Konsert yaratildi: <b>{concert.title}</b>", parse_mode="HTML", reply_markup=get_admin_menu_kb())
            await state.clear()
    except Exception as e:
        await message.answer(f"❌ Xato format. Qayta urinib ko'ring (18:30): {str(e)}")

# ─── Bilet Kiritish (Qatorlar boshqaruvi) ──────────────────────────
@router.callback_query(F.data == "admin_add_tickets")
async def admin_add_tickets_start(callback: CallbackQuery, state: FSMContext):
    async with AsyncSessionLocal() as session:
        concerts = await ConcertService.get_all_concerts(session)
        if not concerts: return await callback.answer("⚠️ Avval konsert yarating!", show_alert=True)
        text = "🎫 Konsertni tanlang:"
        kb = get_admin_sell_concerts_kb(concerts)
        if callback.message.text:
            await callback.message.edit_text(text, reply_markup=kb)
        else:
            await callback.message.delete()
            await callback.message.answer(text, reply_markup=kb)
        await state.set_state(AdminStates.waiting_for_row_count)

@router.callback_query(F.data.startswith("asell_c_"), AdminStates.waiting_for_row_count)
async def select_concert_for_tickets(callback: CallbackQuery, state: FSMContext):
    c_id = int(callback.data.split("_")[2])
    await state.update_data(concert_id=c_id)
    text = "🔢 Nechta qator qo'shmoqchisiz? (Masalan: 30):"
    kb = get_cancel_kb()
    if callback.message.text:
        await callback.message.edit_text(text, reply_markup=kb)
    else:
        await callback.message.delete()
        await callback.message.answer(text, reply_markup=kb)
    await state.set_state(AdminStates.waiting_for_row_count)

@router.message(AdminStates.waiting_for_row_count)
async def process_row_count(message: Message, state: FSMContext):
    if not message.text.isdigit(): return await message.answer("⚠️ Raqam kiriting:")
    count = int(message.text)
    await state.update_data(row_total=count, current_row=1)
    await message.answer(f"💺 <b>1-qator</b> uchun narxni kiriting:", parse_mode="HTML", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_row_price)

@router.message(AdminStates.waiting_for_row_price)
async def process_row_price(message: Message, state: FSMContext):
    await state.update_data(temp_price=message.text)
    data = await state.get_data()
    await message.answer(f"💺 {data['current_row']}-qator uchun <b>joylar sonini</b> kiriting:", parse_mode="HTML", reply_markup=get_cancel_kb())
    await state.set_state(AdminStates.waiting_for_row_seats)

@router.message(AdminStates.waiting_for_row_seats)
async def process_row_seats_final(message: Message, state: FSMContext):
    data = await state.get_data()
    async with AsyncSessionLocal() as session:
        await RowService.create_row(
            session, concert_id=data['concert_id'], 
            row_number=data['current_row'], price=float(data['temp_price']), 
            seat_count=int(message.text)
        )
    
    if data['current_row'] < data['row_total']:
        new_row = data['current_row'] + 1
        await state.update_data(current_row=new_row)
        await message.answer(f"💺 <b>{new_row}-qator</b> uchun narxni kiriting:", parse_mode="HTML", reply_markup=get_cancel_kb())
        await state.set_state(AdminStates.waiting_for_row_price)
    else:
        await message.answer("✅ Barcha qatorlar bazaga kiritildi!", reply_markup=get_admin_menu_kb())
        await state.clear()

# ─── Admin Manual Sotish (Inline) ──────────────────────────────────
@router.callback_query(F.data == "admin_manual_sell")
async def admin_manual_sell_start(callback: CallbackQuery, state: FSMContext):
    text = "👤 Xaridorning <b>Ism Familiyasini</b> kiritishingiz kerak:"
    kb = get_cancel_kb()
    
    if callback.message.text:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
    else:
        await callback.message.delete()
        await callback.message.answer(text, parse_mode="HTML", reply_markup=kb)
    await state.set_state(AdminStates.waiting_for_sell_name)

@router.message(AdminStates.waiting_for_sell_name)
async def process_sell_name(message: Message, state: FSMContext):
    await state.update_data(sell_name=message.text)
    async with AsyncSessionLocal() as session:
        concerts = await ConcertService.get_all_concerts(session)
        await message.answer("🎭 Konsertni tanlang:", reply_markup=get_admin_sell_concerts_kb(concerts))

@router.callback_query(F.data.startswith("asell_c_"))
async def admin_sell_sel_concert(callback: CallbackQuery, state: FSMContext):
    c_id = int(callback.data.split("_")[2])
    async with AsyncSessionLocal() as session:
        rows = await RowService.get_rows_by_concert(session, c_id)
        text = "💺 Qatorni tanlang:"
        kb = get_admin_sell_rows_kb(rows, c_id)
        if callback.message.text:
            await callback.message.edit_text(text, reply_markup=kb)
        else:
            await callback.message.delete()
            await callback.message.answer(text, reply_markup=kb)

@router.callback_query(F.data.startswith("asell_r_"))
async def admin_sell_sel_row(callback: CallbackQuery, state: FSMContext):
    r_id = int(callback.data.split("_")[2])
    async with AsyncSessionLocal() as session:
        stmt = select(Seat).where(Seat.row_id == r_id).order_by(Seat.seat_number)
        seats = (await session.execute(stmt)).scalars().all()
        text = "💺 Joyni tanlang:"
        kb = get_admin_sell_seats_kb(seats, r_id)
        if callback.message.text:
            await callback.message.edit_text(text, reply_markup=kb)
        else:
            await callback.message.delete()
            await callback.message.answer(text, reply_markup=kb)

@router.callback_query(F.data.startswith("asell_s_"))
async def admin_sell_confirm_final(callback: CallbackQuery, state: FSMContext):
    seat_id = int(callback.data.split("_")[2])
    data = await state.get_data()
    async with AsyncSessionLocal() as session:
        ticket = await TicketService.create_ticket(session, user_id=callback.from_user.id, user_full_name=data['sell_name'], seat_id=seat_id)
        res = await session.execute(
            select(Seat, Row, Concert)
            .select_from(Seat)
            .join(Row, Seat.row_id == Row.id)
            .join(Concert, Row.concert_id == Concert.id)
            .where(Seat.id == seat_id)
        )
        seat, row, concert = res.first()
        
        img = create_ticket_image(data['sell_name'], concert.title, row.row_number, seat.seat_number, concert.date.strftime("%Y-%m-%d %H:%M"), ticket.uuid)
        await callback.message.delete()
        await callback.message.answer_photo(types.BufferedInputFile(img.getvalue(), "ticket.png"), caption=f"✅ Chipta yaratildi!\n👤 {data['sell_name']}\n💺 {row.row_number}-qator, {seat.seat_number}-joy", reply_markup=get_admin_menu_kb())
        await state.clear()
