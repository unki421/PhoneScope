from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.keyboards.main import main_keyboard

router = Router()

WELCOME = (
    "<b>PhoneScope</b> — проверка телефонных метаданных и публичной репутации.\n\n"
    "Я могу показать страну, формат, валидность и доступные сведения о плане нумерации, "
    "а также индикаторы публичных жалоб на спам, если подключён источник.\n\n"
    "Я не устанавливаю личность абонента и не ищу частные адреса, аккаунты или утёкшие данные.\n\n"
    "Нажмите «🔎 Проверить номер» и отправьте номер в международном формате, например +380XXXXXXXXX."
)


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer(WELCOME, reply_markup=main_keyboard)
