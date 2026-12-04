import aiohttp

from config.settings import settings


async def check_reputation(e164: str) -> dict:
    """Query an optional JSON feed containing public spam indicators only.

    Expected JSON: {"numbers": {"+123456789": {"reported_spam": true,
    "reports": 3, "source": "Public feed name"}}}
    Do not configure people-search, breached-data, or private-record services.
    """
    url = settings.reputation_feed_url
    if not url:
        return {"summary": "Источник не подключён; репутация не проверялась."}
    if not url.lower().startswith("https://"):
        return {"summary": "Источник отключён: разрешены только HTTPS URL."}

    timeout = aiohttp.ClientTimeout(total=5)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, headers={"Accept": "application/json"}) as response:
                if response.status != 200:
                    return {"summary": f"Источник временно недоступен (HTTP {response.status})."}
                payload = await response.json(content_type=None)
        entry = payload.get("numbers", {}).get(e164, {})
        if not entry:
            return {"summary": "В подключённом публичном источнике совпадений нет."}
        if entry.get("reported_spam"):
            count = int(entry.get("reports", 0))
            source = str(entry.get("source", "Публичный источник"))[:80]
            return {"summary": f"Есть публичные жалобы на спам (сообщений: {count}; источник: {source})."}
        return {"summary": "В подключённом источнике отметка о спаме не найдена."}
    except (aiohttp.ClientError, TimeoutError, ValueError, TypeError):
        return {"summary": "Не удалось получить данные источника."}
