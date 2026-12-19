
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

# BotFather tokenini shu yerga qo'y
TOKEN = "9051239863:AAE8i71EojDHpnovyAB5AvjxDaYUwBygKpk"

dp = Dispatcher()

# Taomlar bazasi
recipes = {
    "🍕 Pizza": {
        "ingredients": [
            ("Un", 300, "g"),
            ("Suv", 200, "ml"),
            ("Pishloq", 200, "g"),
            ("Pomidor sousi", 100, "g"),
            ("Xamirturush", 5, "g"),
            ("Kolbasa", 150, "g")
        ],
        "steps": "1. Xamir qoriladi.\n2. Sous surtiladi.\n"
                 "3. Masalliqlar teriladi.\n"
                 "4. 200°C da 20-25 daqiqa pishiriladi."
    },

    "🥞 Pancake": {
        "ingredients": [
            ("Sut", 250, "ml"),
            ("Un", 150, "g"),
            ("Tuxum", 2, "dona"),
            ("Shakar", 30, "g"),
            ("Yog'", 20, "ml")
        ],
        "steps": "1. Tuxum va shakar aralashtiriladi.\n"
                 "2. Sut va un qo'shiladi.\n"
                 "3. Tova qizdiriladi.\n"
                 "4. Ikki tomoni pishiriladi."
    },

    "🍝 Pasta": {
        "ingredients": [
            ("Makaron", 250, "g"),
            ("Qaymoq", 200, "ml"),
            ("Pishloq", 100, "g"),
            ("Tuz", 5, "g"),
            ("Sariyog'", 30, "g")
        ],
        "steps": "1. Makaron qaynatiladi.\n"
                 "2. Sariyog' eritiladi.\n"
                 "3. Qaymoq va pishloq qo'shiladi.\n"
                 "4. Makaron bilan aralashtiriladi."
    },

    "🍰 Tort": {
        "ingredients": [
            ("Un", 200, "g"),
            ("Tuxum", 4, "dona"),
            ("Shakar", 180, "g"),
            ("Qaymoq", 300, "ml"),
            ("Sut", 100, "ml")
        ],
        "steps": "1. Tuxum va shakar ko'pirtiriladi.\n"
                 "2. Un va sut qo'shiladi.\n"
                 "3. 180°C da 30-40 daqiqa pishiriladi.\n"
                 "4. Sovigach, qaymoq surtiladi."
    },

    "🍳 Omelet": {
        "ingredients": [
            ("Tuxum", 4, "dona"),
            ("Sut", 100, "ml"),
            ("Tuz", 3, "g"),
            ("Yog'", 15, "ml")
        ],
        "steps": "1. Tuxum va sut aralashtiriladi.\n"
                 "2. Tuz qo'shiladi.\n"
                 "3. Tovada past olovda pishiriladi."
    },

    "🍚 Palov": {
        "ingredients": [
            ("Guruch", 500, "g"),
            ("Go'sht", 400, "g"),
            ("Sabzi", 500, "g"),
            ("Piyoz", 150, "g"),
            ("Yog'", 150, "ml"),
            ("Tuz", 10, "g"),
            ("Zira", 5, "g")
        ],
        "steps": "1. Piyoz va go'sht qovuriladi.\n"
                 "2. Sabzi qo'shiladi.\n"
                 "3. Suv va ziravorlar solinadi.\n"
                 "4. Guruch qo'shib dimlanadi."
    }
}

# Har bir foydalanuvchi tanlagan taom
selected = {}

# Asosiy menyu
def main_menu():
    buttons = [
        [KeyboardButton(text="🍽 Taomlar")],
        [KeyboardButton(text="ℹ️ Bot haqida")]
    ]

    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True
    )

# Taomlar menyusi
def food_menu():
    buttons = []

    for food in recipes:
        buttons.append([KeyboardButton(text=food)])

    buttons.append([KeyboardButton(text="🔙 Orqaga")])

    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True
    )

# Porsiya menyusi
def portion_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👤 2 kishi"),
             KeyboardButton(text="👥 4 kishi")],
            [KeyboardButton(text="👨‍👩‍👧 6 kishi"),
             KeyboardButton(text="👨‍👩‍👧‍👦 8 kishi")],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )

# Start
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👩‍🍳 Cooking Botga xush kelibsiz!\n\n"
        "Bu bot sizga mazali taomlar tayyorlashda "
        "yordam beradi!\n\n"
        "🍽 Taomlar bo'limini tanlang.",
        reply_markup=main_menu()
    )

# Taomlar ro'yxati
@dp.message(F.text == "🍽 Taomlar")
async def show_foods(message: Message):
    await message.answer(
        "Qaysi taomni tayyorlamoqchisiz?",
        reply_markup=food_menu()
    )

# Taom tanlash
@dp.message(F.text.in_(recipes.keys()))
async def choose_food(message: Message):
    food = message.text
    selected[message.from_user.id] = food

    await message.answer(
        f"👩‍🍳 {food} tanlandi!\n\n"
        "Necha kishilik tayyorlamoqchisiz?",
        reply_markup=portion_menu()
    )

# Masalliqlarni hisoblash
@dp.message(F.text.in_([
    "👤 2 kishi",
    "👥 4 kishi",
    "👨‍👩‍👧 6 kishi",
    "👨‍👩‍👧‍👦 8 kishi"
]))
async def calculate(message: Message):

    user_id = message.from_user.id

    if user_id not in selected:
        await message.answer("Avval taomni tanlang!")
        return

    food = selected[user_id]

    portions = {
        "👤 2 kishi": 2,
        "👥 4 kishi": 4,
        "👨‍👩‍👧 6 kishi": 6,
        "👨‍👩‍👧‍👦 8 kishi": 8
    }

    people = portions[message.text]

    recipe = recipes[food]

    result = f"{food}\n"
    result += f"👥 {people} kishilik\n\n"
    result += "🛒 Kerakli masalliqlar:\n\n"

    # Asosiy retsept 2 kishilik
    for name, amount, unit in recipe["ingredients"]:
        total = amount * people / 2
        result += f"• {name}: {total:g} {unit}\n"

    result += "\n👩‍🍳 Tayyorlash usuli:\n\n"
    result += recipe["steps"]

    await message.answer(result)

# Orqaga qaytish
@dp.message(F.text == "🔙 Orqaga")
async def back(message: Message):
    await message.answer(
        "Asosiy menyu:",
        reply_markup=main_menu()
    )

# Bot haqida
@dp.message(F.text == "ℹ️ Bot haqida")
async def about(message: Message):
    await message.answer(
        "🍳 Cooking Bot\n\n"
        "Bu bot taom retseptlarini, "
        "masalliqlar miqdorini va "
        "tayyorlash usullarini ko'rsatadi."
    )

# Botni ishga tushirish
async def main():
    bot = Bot(token=TOKEN)
    print("Cooking Bot ishga tushdi!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())