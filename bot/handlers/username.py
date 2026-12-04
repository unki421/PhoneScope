from html import escape

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from core.telegram_username import public_profile_link
from sources.telegram_public import fetch_public_channel_preview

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

    username = parts[1].strip().lstrip("@")
    preview = await fetch_public_channel_preview(username)
    lines = [f"<b>Публичная ссылка:</b> {escape(link)}"]

    if preview:
        lines.append("\n<b>Открытая страница Telegram:</b>")
        if preview.get("title"):
            lines.append(f"<b>Название:</b> {escape(preview['title'])}")
        if preview.get("description"):
            lines.append(f"<b>Описание:</b> {escape(preview['description'])}")
        lines.append(f"<b>Тип страницы:</b> {escape(preview.get('type') or 'не указан')}")
        lines.append("\nДанные взяты только из общедоступного предпросмотра канала/публичной страницы.")
    else:
        lines.append(
            "\nПубличный предпросмотр канала не найден или недоступен. "
            "Для обычных личных профилей Telegram не предоставляет боту публичный "
            "список участников, историю username, телефон, email или связанные аккаунты."
        )

    await message.answer("\n".join(lines), disable_web_page_preview=True)
