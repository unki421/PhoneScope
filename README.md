# PhoneScope

Telegram-based phone-number metadata and public reputation checker.

## Scope and privacy
PhoneScope reports numbering metadata only: validity, country, international format, possible number type, and numbering/carrier metadata when the local numbering library has it. Reputation results are limited to explicitly configured public spam/reputation feeds.

The Telegram username command returns a public t.me link and, when Telegram exposes it, reads the public channel preview page for its title and description. It does not enumerate people, infer age or email, reveal private phone numbers, historical usernames, account ownership, contacts, or membership in private groups/chats.

Only submit numbers you are authorized to check. Search results and carrier metadata can be incomplete or outdated. Number portability means the original carrier is not necessarily the current carrier.

## Features
- International number parsing via `phonenumbers` (supports +380, +7, +375 and other regions).
- Country, validity, possible-number and number-type metadata.
- Optional public spam/reputation feed with report count, categories, source and update date (no provider enabled by default).
- Telegram username validation, public profile link, and best-effort public channel preview (title/description only).
- Telegram UI with lookup, help and recent masked history.
- SQLite stores only a keyed digest and masked display, not the full submitted number.
- Per-user cooldown and basic request validation.

## Run locally
1. Use Python 3.12+.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`.
3. Install dependencies: `pip install -r requirements.txt`.
4. Run: `python main.py`.

Create a Telegram bot with BotFather and keep the token private. Never commit `.env`.

## Docker
```bash
cp .env.example .env
# Set BOT_TOKEN in .env
docker compose up --build -d
```

## Tests
```bash
pip install -r requirements.txt
pytest -q
```

## Configuration
- `BOT_TOKEN`: required Telegram bot token.
- `DATABASE_PATH`: SQLite path (default `data/phonescope.sqlite3`).
- `LOOKUP_COOLDOWN_SECONDS`: per-user cooldown (default 5).
- `REPUTATION_FEED_URL`: optional HTTPS JSON feed URL. The feed must contain public spam/reputation indicators only; see the schema below. Redirects and oversized responses are rejected. Do not configure personal-data or breach/leak sources.

### Reputation feed format

The configured endpoint should return JSON with a `numbers` object keyed by E.164 number. Each entry may contain `reported_spam` (boolean), `reports` (integer), `categories` (list), `source` and `updated_at`. Example: `{"numbers":{"+380501234567":{"reported_spam":true,"reports":4,"categories":["spam","scam"],"source":"Public feed","updated_at":"2026-12-01"}}}`.

If no trusted public feed is configured, PhoneScope reports that reputation was not checked. A missing match is not proof that a number is safe.

## Disclaimer
This software is an informational tool, not an identity-verification or law-enforcement system. Do not use it to harass, stalk, discriminate against, or make consequential decisions about people.
