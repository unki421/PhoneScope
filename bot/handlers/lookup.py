import asyncio
import logging
import time

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from config.settings import settings
from core.phone_parser import parse_phone
from core.report_builder import build_report
from database.db import add_lookup, get_history
from sources.reputation import check_reputation

router = Router()
log = logging.getLogger(__name__)
_last_request: dict[int, float] = {}


async def process_lookup(message: Message, raw_number: str) -> None:
    user_id = message.from_user.id if message.from_user else 0
    now = time.monotonic()
    previous = _last_request.get(user_id, 0.0)
    if now - previous < settings.lookup_cooldown_seconds:
        await message.answer("Слишком часто. Подождите несколько секунд.")
        return
    _last_request[user_id] = now

    result = parse_phone(raw_number)
    if not result:
        await message.answer("Не удалось разобрать номер. Используйте международный формат, например +380XXXXXXXXX.")
        return

    reputation = await check_reputation(result["e164"])
    report = build_report(result, reputation)
    await add_lookup(user_id, result["e164"])
    await message.answer(report)


@router.message(Command("lookup"))
async def lookup_command(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) != 2:
        await message.answer("Использование: /lookup +380XXXXXXXXX")
        return
    await process_lookup(message, parts[1])


@router.message(F.text == "🔎 Проверить номер")
async def lookup_prompt(message: Message) -> None:
    await message.answer("Отправьте номер в международном формате, например +380XXXXXXXXX.")


@router.message(F.text.regexp(r"^\+?[0-9() .-]{7,25}$"))
async def lookup_text(message: Message) -> None:
    await process_lookup(message, message.text or "")


@router.message(Command("history"))
@router.message(F.text == "🕘 История")
async def history(message: Message) -> None:
    user_id = message.from_user.id if message.from_user else 0
    rows = await get_history(user_id)
    if not rows:
        await message.answer("История пока пуста.")
        return
    lines = ["<b>Последние проверки</b>"]
    lines.extend(f"• {masked} — {created}" for masked, created in rows)
    await message.answer("\n".join(lines))
