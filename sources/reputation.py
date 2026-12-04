import ipaddress
import json
from urllib.parse import urlsplit

import aiohttp

from config.settings import settings

MAX_FEED_BYTES = 256 * 1024
MAX_REPORTS = 1_000_000


def _safe_feed_url(value: str) -> bool:
    """Accept administrator-configured HTTPS endpoints, never local/IP targets."""
    try:
        parsed = urlsplit(value)
        if parsed.scheme.lower() != "https" or not parsed.hostname:
            return False
        if parsed.username or parsed.password:
            return False
        host = parsed.hostname.lower().rstrip(".")
        if host in {"localhost", "localhost.localdomain"} or "." not in host:
            return False
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            return True
        return address.is_global
    except ValueError:
        return False


def _normalize_entry(entry: object) -> dict | None:
    if not isinstance(entry, dict):
        return None

    reported = entry.get("reported_spam", False)
    if not isinstance(reported, bool):
        return None

    try:
        reports = max(0, min(int(entry.get("reports", 0)), MAX_REPORTS))
    except (TypeError, ValueError, OverflowError):
        reports = 0

    raw_categories = entry.get("categories", [])
    if isinstance(raw_categories, str):
        raw_categories = [raw_categories]
    if not isinstance(raw_categories, list):
        raw_categories = []
    categories = [
        str(item).strip()[:40]
        for item in raw_categories[:8]
        if isinstance(item, (str, int)) and str(item).strip()
    ]

    source = entry.get("source", "Публичный источник")
    updated_at = entry.get("updated_at")
    return {
        "reported_spam": reported,
        "reports": reports,
        "categories": categories,
        "source": str(source)[:80],
        "updated_at": str(updated_at)[:40] if updated_at else "",
    }


async def check_reputation(e164: str) -> dict:
    """Read public spam indicators from an administrator-configured JSON feed.

    Expected JSON:
    {
      "numbers": {
        "+123456789": {
          "reported_spam": true,
          "reports": 3,
          "categories": ["spam", "scam"],
          "source": "Public feed",
          "updated_at": "2026-12-01"
        }
      }
    }

    Only configure a trusted public spam/reputation feed. Never use people-search,
    breached-data, or private-record services.
    """
    url = settings.reputation_feed_url
    if not url:
        return {"summary": "Источник не подключён; репутация не проверялась."}
    if not _safe_feed_url(url):
        return {"summary": "Источник отключён: нужен безопасный HTTPS-адрес публичного источника."}

    timeout = aiohttp.ClientTimeout(total=6, connect=3)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                url,
                headers={"Accept": "application/json"},
                allow_redirects=False,
            ) as response:
                if response.status != 200:
                    return {"summary": f"Источник временно недоступен (HTTP {response.status})."}
                if response.content_length is not None and response.content_length > MAX_FEED_BYTES:
                    return {"summary": "Источник отклонён: ответ слишком большой."}
                raw = await response.content.read(MAX_FEED_BYTES + 1)
                if len(raw) > MAX_FEED_BYTES:
                    return {"summary": "Источник отклонён: ответ слишком большой."}

        payload = json.loads(raw.decode("utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("numbers"), dict):
            return {"summary": "Источник вернул данные в неизвестном формате."}

        entry = _normalize_entry(payload["numbers"].get(e164))
        if entry is None:
            return {"summary": "В подключённом публичном источнике совпадений нет."}

        if not entry["reported_spam"]:
            return {
                "summary": "В подключённом источнике отметка о спаме не найдена.",
                **entry,
            }

        summary = f"Есть публичные жалобы: {entry['reports']}."
        if entry["categories"]:
            summary += " Категории: " + ", ".join(entry["categories"]) + "."
        return {"summary": summary, **entry}
    except (aiohttp.ClientError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
        return {"summary": "Не удалось получить или разобрать данные источника."}
