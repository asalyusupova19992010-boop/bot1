import asyncio
import sqlite3
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)

# Токен от BotFather
TOKEN = "9102070465:AAHTDkdYZVSpEthr3m50XQILgzIPqBx6rMg"

# Часовой пояс Узбекистана
TZ = ZoneInfo("Asia/Tashkent")

dp = Dispatcher()

# База данных оценок
db = sqlite3.connect("school.db")
db.execute("""
CREATE TABLE IF NOT EXISTS grades (
    user_id INTEGER,
    subject TEXT,
    grade INTEGER
)
""")
db.commit()

# Расписание уроков — пример
dars jadvali = {
    0: ["English", "Math", "History", "Biology"],
    1: ["Math", "English", "Chemistry", "Law"],
    2: ["Biology", "English", "Physics", "Math"],
    3: ["History", "Math", "English", "Chemistry"],
    4: ["English", "Biology", "Math", "Law"],
}

# Время начала и конца уроков
dars tugashi = [
    ("08:00", "08:45"),
    ("08:55", "09:40"),
    ("09:50", "10:35"),
    ("10:45", "11:30"),
    ("11:40", "12:25"),
    ("12:35", "13:20"),
    ("13:30", "14:15")
]

kunlar = [
    "Dushanba", "Seshanba", "Chorshanba",
    "Payshanba", "Juma", "Shanba", "Yakshanba"
]

# Кнопки меню
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📚 Dars jadvali"),
            KeyboardButton(text="📊 Baholar")
        ],
        [
            KeyboardButton(text="📅 Bugun"),
            KeyboardButton(text="📅 Ertaga")
        ],
        [
            KeyboardButton(text="⏰ Dars tugashi")
        ]
    ],
    resize_keyboard=True
)

# Функция расписания
def get_schedule(date):
    day = date.weekday()
    lessons = schedule[day]

    result = f"📅 {days[day]}\n\n"

    if not lessons:
        return result + "Bugun dars yo'q!"

    for i, subject in enumerate(lessons):
        start, end = lesson_times[i]

        result += (
            f"{i + 1}. {subject}\n"
            f"⏰ {start} – {end}\n\n"
        )

    return result


# Запуск бота
@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Assalomu alaykum! 👋\n"
        "Sinf yordamchisi botiga xush kelibsiz!\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=keyboard
    )


# Сегодняшнее расписание
@dp.message(F.text.in_(["📚 Dars jadvali", "📅 Bugun"]))
async def today(message: Message):
    now = datetime.now(TZ)
    await message.answer(get_schedule(now))


# Завтрашнее расписание
@dp.message(F.text == "📅 Ertaga")
async def tomorrow(message: Message):
    date = datetime.now(TZ) + timedelta(days=1)
    await message.answer(get_schedule(date))


# Оценки
@dp.message(F.text == "📊 Baholar")
async def grades(message: Message):
    cursor = db.execute(
        "SELECT subject, grade FROM grades WHERE user_id = ?",
        (message.from_user.id,)
    )

    rows = cursor.fetchall()

    if not rows:
        await message.answer("Hozircha baholar yo'q.")
        return

    result = "📊 Sizning baholaringiz:\n\n"

    for subject, grade in rows:
        result += f"📚 {subject}: {grade}\n"

    await message.answer(result)


# Добавление оценки
@dp.message(Command("baho"))
async def add_grade(message: Message):
    try:
        parts = message.text.split()
        subject = parts[1]
        grade = int(parts[2])

        if not 1 <= grade <= 5:
            raise ValueError

        db.execute(
            "INSERT INTO grades VALUES (?, ?, ?)",
            (message.from_user.id, subject, grade)
        )
        db.commit()

        await message.answer("✅ Baho saqlandi!")

    except (ValueError, IndexError):
        await message.answer(
            "Misol: /baho English 5"
        )


# Когда заканчивается урок
@dp.message(F.text == "⏰ Dars tugashi")
async def lesson_end(message: Message):
    now = datetime.now(TZ)
    lessons = schedule[now.weekday()]
    current = now.strftime("%H:%M")

    for i, subject in enumerate(lessons):
        start, end = lesson_times[i]

        if start <= current < end:
            await message.answer(
                f"📚 Hozirgi dars: {subject}\n"
                f"⏰ Dars {end} da tugaydi."
            )
            return

    await message.answer("Hozir dars yo'q.")


# Запуск программы
async def main():
    bot = Bot(token=TOKEN)
    print("Sinf yordamchisi bot ishga tushdi!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
