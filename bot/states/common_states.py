from aiogram.fsm.state import StatesGroup, State

class AdminStates(StatesGroup):
    # Konsert yaratish (Bosqichma-bosqich)
    waiting_for_concert_image = State()
    waiting_for_concert_title = State()
    waiting_for_concert_desc = State()
    waiting_for_concert_date = State()   # Kun (yoki yil/oy/kun oqimi)
    waiting_for_concert_month = State()
    waiting_for_concert_year = State()
    waiting_for_concert_time = State()   # Soat:Daqiqa
    
    # Bilet (Qatorlar) boshqaruvi
    waiting_for_row_count = State()
    waiting_for_row_selection = State()  # Qaysi qatorni sozlashni tanlash
    waiting_for_row_price = State()
    waiting_for_row_seats = State()
    
    # Manual bilet sotish (Interaktiv)
    waiting_for_sell_name = State()
    waiting_for_sell_concert_id = State()
    waiting_for_sell_row_id = State()
    waiting_for_sell_seat_id = State()

class UserStates(StatesGroup):
    browsing_concerts = State()
    selecting_row = State()
    selecting_seat = State()
    confirming_booking = State()
