from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()

HELP_TEXT = (
    "<b>Команды PhoneScope</b>\n"
    "/start — главное меню\n"
    "/lookup +380XXXXXXXXX — проверить формат и нумерационные метаданные\n"
    "/username @username — получить ссылку на публичный Telegram-профиль\n"
    "/history — последние проверки (номера маскируются)\n"
    "/help — эта справка\n\n"
    "Публичная репутация показывает жалобы на спам только при подключённом источнике. "
    "Жалобы не доказывают мошенничество. Проверка username не раскрывает скрытые данные, "
    "историю имён, почту, телефон или связанные аккаунты.\n\n"
    "Поддерживаются международные номера разных стран. Указывайте + и код страны. "
    "Результаты могут быть неполными; перенос номера может сделать сведения об исходном операторе устаревшими."
)


@router.message(Command("help"))
@router.message(F.text == "ℹ️ Помощь")
async def help_command(message: Message) -> None:
    await message.answer(HELP_TEXT)
