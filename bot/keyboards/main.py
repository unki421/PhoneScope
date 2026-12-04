from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔎 Проверить номер")],
        [KeyboardButton(text="🕘 История"), KeyboardButton(text="ℹ️ Помощь")],
    ],
    resize_keyboard=True,
)
