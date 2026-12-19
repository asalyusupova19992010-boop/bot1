
import asyncio
import sqlite3
import logging

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

from apscheduler.schedulers.asyncio import AsyncIOScheduler


# =====================================
# 1. BOT SOZLAMALARI
# =====================================

TOKEN = "9197134388:AAGmXuhYlSp40YFt_Wtd82gl2WD3oIw3BJg"

ADMIN_ID = 123456789

DB = "sinf_yordamchisi.db"

TZ = ZoneInfo("Asia/Tashkent")

bot = Bot(token=TOKEN)
dp = Dispatcher()

logging.basicConfig(level=logging.INFO)


# =====================================
# 2. BAZA YARATISH
# =====================================

def database():

    with sqlite3.connect(DB) as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT,
            lesson TEXT
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS homework (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            task TEXT
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT
        )
        """)


# =====================================
# 3. ASOSIY TUGMALAR
# =====================================

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📅 Bugungi jadval"),
            KeyboardButton(text="📅 Ertangi jadval")
        ],
        [
            KeyboardButton(text="📚 Uy vazifasi"),
            KeyboardButton(text="📢 E'lonlar")
        ],
        [
            KeyboardButton(text="ℹ️ Yordam")
        ]
    ],
    resize_keyboard=True
)


# =====================================
# 4. KUNLAR
# =====================================

DAYS = {
    0: "dushanba",
    1: "seshanba",
    2: "chorshanba",
    3: "payshanba",
    4: "juma",
    5: "shanba",
    6: "yakshanba"
}


# =====================================
# 5. ADMIN TEKSHIRISH
# =====================================

def admin(user_id):

    return user_id == ADMIN_ID


# =====================================
# 6. JADVALNI OLISH
# =====================================

def get_schedule(day):

    with sqlite3.connect(DB) as conn:

        data = conn.execute(
            "SELECT lesson FROM schedule WHERE day = ? ORDER BY id",
            (day,)
        ).fetchall()

    if not data:
        return "Bu kun uchun jadval hali kiritilmagan."

    text = ""

    for number, lesson in enumerate(data, 1):

        text += f"{number}. {lesson[0]}\n"

    return text


# =====================================
# 7. START
# =====================================

@dp.message(CommandStart())
async def start(message: Message):

    with sqlite3.connect(DB) as conn:

        conn.execute(
            "INSERT OR IGNORE INTO users VALUES (?)",
            (message.from_user.id,)
        )

    await message.answer(
        "👋 Assalomu alaykum!\n\n"
        "🤖 Sinf yordamchisi botiga xush kelibsiz!\n\n"
        "Kerakli bo'limni tanlang 👇",
        reply_markup=keyboard
    )


# =====================================
# 8. TELEGRAM ID
# =====================================

@dp.message(Command("myid"))
async def myid(message: Message):

    await message.answer(
        f"Sizning ID raqamingiz: {message.from_user.id}"
    )


# =====================================
# 9. BUGUNGI JADVAL
# =====================================

@dp.message(Command("bugun"))
@dp.message(F.text == "📅 Bugungi jadval")
async def today(message: Message):

    day = DAYS[datetime.now(TZ).weekday()]

    await message.answer(
        f"📅 BUGUNGI JADVAL\n\n{get_schedule(day)}"
    )


# =====================================
# 10. ERTANGI JADVAL
# =====================================

@dp.message(Command("ertaga"))
@dp.message(F.text == "📅 Ertangi jadval")
async def tomorrow(message: Message):

    tomorrow_date = datetime.now(TZ).date() + timedelta(days=1)

    day = DAYS[tomorrow_date.weekday()]

    await message.answer(
        f"📅 ERTANGI JADVAL\n\n{get_schedule(day)}"
    )


# =====================================
# 11. UY VAZIFASI
# =====================================

@dp.message(Command("vazifa"))
@dp.message(F.text == "📚 Uy vazifasi")
async def homework(message: Message):

    with sqlite3.connect(DB) as conn:

        data = conn.execute(
            "SELECT subject, task FROM homework ORDER BY id DESC"
        ).fetchall()

    if not data:

        await message.answer("📚 Hozircha vazifalar yo'q.")

        return

    text = "📚 UY VAZIFALARI\n\n"

    for subject, task in data:

        text += f"📖 {subject}\n📝 {task}\n\n"

    await message.answer(text)


# =====================================
# 12. E'LONLAR
# =====================================

@dp.message(Command("elon"))
@dp.message(F.text == "📢 E'lonlar")
async def announcements(message: Message):

    with sqlite3.connect(DB) as conn:

        data = conn.execute(
            "SELECT text FROM announcements ORDER BY id DESC"
        ).fetchall()

    if not data:

        await message.answer("📢 Hozircha e'lonlar yo'q.")

        return

    text = "📢 SINF E'LONLARI\n\n"

    for item in data:

        text += f"🔔 {item[0]}\n\n"

    await message.answer(text)


# =====================================
# 13. YORDAM
# =====================================

@dp.message(Command("yordam"))
@dp.message(F.text == "ℹ️ Yordam")
async def help_user(message: Message):

    await message.answer(
        "📌 BOT BUYRUQLARI:\n\n"
        "/start - Boshlash\n"
        "/bugun - Bugungi jadval\n"
        "/ertaga - Ertangi jadval\n"
        "/vazifa - Uy vazifasi\n"
        "/elon - E'lonlar\n"
        "/myid - Telegram ID\n"
        "/admin - Admin panel"
    )


# =====================================
# 14. ADMIN PANEL
# =====================================

@dp.message(Command("admin"))
async def admin_panel(message: Message):

    if not admin(message.from_user.id):

        await message.answer("⛔ Siz admin emassiz!")

        return

    await message.answer(
        "👨‍💻 ADMIN PANEL\n\n"
        "Jadval qo'shish:\n"
        "/addjadval dushanba | Matematika 08:00\n\n"
        "Vazifa qo'shish:\n"
        "/addvazifa Ingliz tili | Unit 5\n\n"
        "E'lon qo'shish:\n"
        "/addelon Ertaga yig'ilish bo'ladi."
    )


# =====================================
# 15. JADVAL QO'SHISH
# =====================================

@dp.message(Command("addjadval"))
async def add_schedule(message: Message):

    if not admin(message.from_user.id):

        await message.answer("⛔ Ruxsat yo'q!")

        return

    try:

        data = message.text.split(maxsplit=1)[1]

        day, lesson = data.split("|", 1)

        day = day.strip().lower()
        lesson = lesson.strip()

        if day not in DAYS.values() or not lesson:
            raise ValueError

        with sqlite3.connect(DB) as conn:

            conn.execute(
                "INSERT INTO schedule (day, lesson) VALUES (?, ?)",
                (day, lesson)
            )

        await message.answer("✅ Jadvalga qo'shildi!")

    except (IndexError, ValueError):

        await message.answer(
            "Format:\n"
            "/addjadval dushanba | Matematika 08:00"
        )


# =====================================
# 16. VAZIFA QO'SHISH
# =====================================

@dp.message(Command("addvazifa"))
async def add_homework(message: Message):

    if not admin(message.from_user.id):

        await message.answer("⛔ Ruxsat yo'q!")

        return

    try:

        data = message.text.split(maxsplit=1)[1]

        subject, task = data.split("|", 1)

        subject = subject.strip()
        task = task.strip()

        if not subject or not task:
            raise ValueError

        with sqlite3.connect(DB) as conn:

            conn.execute(
                "INSERT INTO homework (subject, task) VALUES (?, ?)",
                (subject, task)
            )

        await message.answer("✅ Uy vazifasi qo'shildi!")

    except (IndexError, ValueError):

        await message.answer(
            "Format:\n"
            "/addvazifa Ingliz tili | Unit 5"
        )


# =====================================
# 17. E'LON QO'SHISH
# =====================================

@dp.message(Command("addelon"))
async def add_announcement(message: Message):

    if not admin(message.from_user.id):

        await message.answer("⛔ Ruxsat yo'q!")

        return

    try:

        text = message.text.split(maxsplit=1)[1].strip()

        if not text:
            raise ValueError

        with sqlite3.connect(DB) as conn:

            conn.execute(
                "INSERT INTO announcements (text) VALUES (?)",
                (text,)
            )

        await message.answer("✅ E'lon saqlandi!")

    except (IndexError, ValueError):

        await message.answer(
            "Masalan:\n"
            "/addelon Ertaga yig'ilish bo'ladi."
        )


# =====================================
# 18. AVTOMATIK ESLATMA
# =====================================

async def reminder():

    day = DAYS[datetime.now(TZ).weekday()]

    schedule = get_schedule(day)

    if schedule.startswith("Bu kun uchun"):
        return

    with sqlite3.connect(DB) as conn:

        users = conn.execute(
            "SELECT user_id FROM users"
        ).fetchall()

    for user in users:

        try:

            await bot.send_message(
                user[0],
                f"☀️ Xayrli tong!\n\n"
                f"📅 Bugungi dars jadvali:\n\n{schedule}"
            )

        except Exception as error:

            logging.warning(f"Xabar yuborilmadi: {error}")


# =====================================
# 19. BOTNI ISHGA TUSHIRISH
# =====================================

async def main():

    database()

    scheduler = AsyncIOScheduler(timezone=TZ)

    scheduler.add_job(
        reminder,
        "cron",
        hour=7,
        minute=0,
        id="daily_reminder",
        replace_existing=True
    )

    scheduler.start()

    print("BOT ISHGA TUSHDI!")

    try:

        await dp.start_polling(bot)

    finally:

        scheduler.shutdown(wait=False)

        await bot.session.close()


if __name__ == "__main__":

    asyncio.run(main())
