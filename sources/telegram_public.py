from html.parser import HTMLParser
from urllib.parse import quote

import aiohttp


class _OpenGraphParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.values: dict[str, str] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "meta":
            return
        data = {key.lower(): value for key, value in attrs if value is not None}
        key = (data.get("property") or data.get("name") or "").lower()
        value = data.get("content", "").strip()
        if key in {"og:title", "og:description", "og:type"} and value:
            self.values[key] = value[:500]


async def fetch_public_channel_preview(username: str) -> dict[str, str] | None:
    """Fetch only Telegram's public channel preview page; never accesses member lists."""
    safe_username = username.lstrip("@")
    url = f"https://t.me/s/{quote(safe_username, safe='')}"
    timeout = aiohttp.ClientTimeout(total=8, connect=4)
    headers = {"User-Agent": "PhoneScope/1.0 (+public Telegram preview)"}

    try:
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get(url, allow_redirects=False) as response:
                if response.status != 200:
                    return None
                if "text/html" not in response.headers.get("Content-Type", "").lower():
                    return None
                body = await response.content.read(512 * 1024 + 1)
                if len(body) > 512 * 1024:
                    return None
    except (aiohttp.ClientError, TimeoutError):
        return None

    parser = _OpenGraphParser()
    parser.feed(body.decode("utf-8", errors="replace"))
    values = parser.values
    if not values.get("og:title") and not values.get("og:description"):
        return None
    return {
        "title": values.get("og:title", ""),
        "description": values.get("og:description", ""),
        "type": values.get("og:type", ""),
        "url": url,
    }
