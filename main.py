import asyncio
import logging
import os
import requests
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from dotenv import load_dotenv

# === Загрузка токена ===
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# === Настройки Airtable ===
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
AIRTABLE_TABLE_NAME = os.getenv("AIRTABLE_TABLE_NAME")

AIRTABLE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_NAME}"
HEADERS = {
    "Authorization": f"Bearer {AIRTABLE_API_KEY}",
    "Content-Type": "application/json"
}

def save_to_airtable(user_id, username):
    data = {
        "fields": {
            "Telegram ID": str(user_id),
            "Username": username or "Без имени"
        }
    }
    try:
        r = requests.post(AIRTABLE_URL, headers=HEADERS, json=data)
        print("📤 Airtable response:", r.status_code, r.text)
    except Exception as e:
        print("⚠️ Ошибка при сохранении в Airtable:", e)

# === Инициализация ===
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)

# === Простая память для состояний ===
user_progress = {}

# === Клавиатуры ===
start_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🎃 Başla / Start", callback_data="start_quiz")]
    ]
)

# Вопрос 1
question1_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="A. Cadılar Bayramı", callback_data="q1_A")],
        [InlineKeyboardButton(text="B. Kanlı Bayram", callback_data="q1_B")],
        [InlineKeyboardButton(text="C. Kork ve Kaç", callback_data="q1_C")],
    ]
)

# Вопрос 2
question2_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="A. Komedi filmi", callback_data="q2_A")],
        [InlineKeyboardButton(text="B. Korku filmi", callback_data="q2_B")],
        [InlineKeyboardButton(text="C. Belgesel", callback_data="q2_C")],
    ]
)

# === Обработчики ===

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    text = (
        "Hoş geldiniz!\n"
        "Добро пожаловать на турецкий Хэллоуин! 🎃\n\n"
        "В программе — конкурс на самый страшный костюм среди турецких времён глагола, цен на мясо в Стамбуле и слова\n"
        "muvaffakiyetsizleştiricileştiriveremeyebileceklerimizdenmişsinizcesine!\n\n"
        "Испугались? 😈 Если нет — вас ждут интересные задания, вопросы и призы!\n"
        "Каждый день — новый подарок от нашей школы.\n\n"
        "Чтобы начать, нажимай 👉 Start!"
    )
    await message.answer(text, reply_markup=start_keyboard)


@dp.callback_query(lambda c: c.data == "start_quiz")
async def start_quiz(callback: types.CallbackQuery):
    user_progress[callback.from_user.id] = {"step": 1}
    save_to_airtable(callback.from_user.id, callback.from_user.username)
    await callback.message.answer(
        "Итак, начнём с парочки несложных вопросов!\n\n"
        "1️⃣ Как называется Хэллоуин на турецком?\n\n",
        reply_markup=question1_keyboard
    )
    await callback.answer()


# === Вопрос 1 ===
@dp.callback_query(lambda c: c.data.startswith("q1_"))
async def question1(callback: types.CallbackQuery):
    answer = callback.data.split("_")[1]
    user_progress[callback.from_user.id]["q1"] = answer

    if answer == "A":
        await callback.message.answer("✅ Молодец, ты уже почти у цели! 💪")
    else:
        await callback.message.answer("❌ Не совсем… правильный вариант 😅")

    await asyncio.sleep(1)
    await callback.message.answer(
        "Cadılar Bayramı! 🎃\n"
        "Держи второй вопрос и проверь себя:\n\n"
        "К какому жанру относятся фильмы «Дракула», «Хэллоуин убивает» и «Дом 1000 смертей»?\n\n",
        reply_markup=question2_keyboard
    )
    await callback.answer()


# === Вопрос 2 ===
@dp.callback_query(lambda c: c.data.startswith("q2_"))
async def question2(callback: types.CallbackQuery):
    answer = callback.data.split("_")[1]
    user_progress[callback.from_user.id]["q2"] = answer

    if answer == "B":
        await callback.message.answer("🎉 Молодец, так держать! 💪 Вот твоя методичка:")
        try:
            await bot.send_document(
                callback.from_user.id,
                types.FSInputFile("Halloween _ слова.pdf"),
                caption="📘 Методичка к Хэллоуину от LinguaTurca 🎃"
            )
        except Exception as e:
            print("⚠️ Ошибка при отправке PDF файла:", e)
    else:
        await callback.message.answer(
            "😌 Не переживай! Ошибаться — это нормально, главное не переставать пытаться.\n\n"
            "Сегодня твой утешительный приз — промокод HALLOWEEN_TR на скидку 15% на обучение в школе LinguaTurca.\n\n"
            "Пиши нам в директ и получай бесплатную консультацию + проверку уровня языка 🎁",
            parse_mode="Markdown"
        )

    await asyncio.sleep(1)
    await callback.message.answer("👻 Хочешь продолжение завтра? Подпишись, чтобы не пропустить новый день!")
    await callback.answer()


# === Запуск ===
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
