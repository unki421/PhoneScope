import re

_USERNAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{4,31}$")


def public_profile_link(value: str) -> str | None:
    """Return a t.me link for a syntactically valid public Telegram username."""
    username = value.strip()
    if username.startswith("@"):
        username = username[1:]
    if not _USERNAME_RE.fullmatch(username):
        return None
    return f"https://t.me/{username}"
