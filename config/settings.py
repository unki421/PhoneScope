import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "").strip()
    database_path: str = os.getenv("DATABASE_PATH", "data/phonescope.sqlite3")
    lookup_cooldown_seconds: int = max(1, int(os.getenv("LOOKUP_COOLDOWN_SECONDS", "5")))
    reputation_feed_url: str = os.getenv("REPUTATION_FEED_URL", "").strip()


settings = Settings()
