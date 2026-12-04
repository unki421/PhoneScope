from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from core.telegram_username import public_profile_link

router = Router()


@router.message(Command("username"))
async def username_command(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) != 2:
        await message.answer("Использование: /username @username")
        return

    link = public_profile_link(parts[1])
    if not link:
        await message.answer(
            "Некорректный username. Укажите публичное имя Telegram длиной 5–32 символа "
            "(латинские буквы, цифры и _), например /username @example."
        )
        return

    await message.answer(
        f"<b>Публичная ссылка:</b> {link}\n\n"
        "Это только ссылка на профиль. Telegram не предоставляет через неё историю имён, "
        "скрытую почту, номер телефона, данные регистрации или список связанных аккаунтов."
    )
