# Konsert Ticket System

Telegram bot orqali konsert bileti sotish tizimi va QR skaner ekotizimi.

## 🚀 Texnologiyalar
- **Backend:** FastAPI (Python 3.12)
- **Bot:** aiogram 3.x
- **Database:** PostgreSQL (SQLAlchemy + Asyncpg)
- **Frontend:** Vanilla JS (HTML5 Camera QR Scanner)
- **Deployment:** Docker & Docker Compose

## 🛠 O'rnatish

1. `.env` faylini to'ldiring:
   ```env
   BOT_TOKEN=tokiningiz
   ADMIN_IDS=id1,id2
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/konsert_db
   ```

2. Docker orqali ishga tushiring:
   ```bash
   docker-compose up --build
   ```

## 📋 Foydalanish
- **Admin:** Botga kiring, `/start` bosing. Admin menyusi chiqadi.
- **Konsert yaratish:** "🎭 Konsert boshqaruvi" orqali ma'lumotlarni kiriting.
- **Sotib olish:** Foydalanuvchilar konsertni tanlab joy bron qilishadi.
- **Tasdiqlash:** Admin `/confirm <user_id> <seat_id> <full_name>` buyrug'i bilan biletni tasdiqlaydi.
- **Skaner:** `frontend/index.html` faylini oching (yoki Netlifyga qo'ying).

## 🛡 Xavfsizlik
- QR kodlar UUID tokenlar bilan himoyalangan.
- Har bir bilet faqat 1 marta skaner qilinadi.
- Skaner loglari saqlanadi.
