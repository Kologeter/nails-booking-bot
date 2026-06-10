# 💅 Nail Salon Booking Bot

[Русская версия](README.ru.md)

![Python](https://img.shields.io/badge/python-3.12-blue)
![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A Telegram bot that lets a nail salon take appointments right in the chat. Clients book in a few taps; the owner runs the whole schedule from the same bot — no phone calls, no paper notebook.

> **Project status:** a real, working hobby project, cleaned up for public use. Runs in **long-polling** mode. The calendar, weather and AI features are optional and turned off by default.

## Features

**Core** (works with just a bot token, PostgreSQL and Redis):
- Book an appointment: pick a service → day → time.
- View, cancel your bookings; get a reminder the day before and an hour before.
- Price list, portfolio and salon address with a map link.
- **Admin panel:** clients today/tomorrow, open/close time slots, manage services and prices, book a client manually, mass mailing, blacklist, upload price/portfolio photos.

**Optional** (each behind an on/off flag in `.env`):
- `ENABLE_CALDAV` — push every booking to a CalDAV calendar (e.g. Radicale).
- `ENABLE_WEATHER` — add an AccuWeather forecast to the "one hour before" reminder.
- `ENABLE_AI` — nail-care tips and design ideas via OpenAI.

## Tech stack

aiogram 3 (long polling) · PostgreSQL + SQLAlchemy 2 (async) · Redis (FSM state) · APScheduler (reminders & daily mailing) · Docker.

## Quick start

### Option 1 — Docker (recommended)

Brings up PostgreSQL, Redis and the bot with one command.

```bash
git clone <your-repo-url>
cd nails-booking-bot
cp .env.example .env
# In .env fill in the "Telegram" block (BOT_TOKEN, ADMINS_ID, ADMIN_CHAT_ID, MASTER_ID).
# Database and Redis hosts are wired automatically inside compose.
docker compose up --build
```

Open your bot in Telegram and send `/start`.

### Option 2 — Local

You need your own PostgreSQL and Redis running.

```bash
git clone <your-repo-url>
cd nails-booking-bot
pip install -r requirements.txt
cp .env.example .env          # fill in BOT_TOKEN + your DB/Redis connection
python app.py
```

On the first run the bot creates its tables and seeds the default settings.

> Get a token from [@BotFather](https://t.me/BotFather); find your Telegram ID via [@userinfobot](https://t.me/userinfobot). Every variable is commented in `.env.example`.

## Architecture

```
Telegram ──(long polling)──> aiogram Dispatcher
                                  │
        ┌─────────────────────────┼─────────────────────────┐
   handlers/ (commands,      FSM state in Redis         APScheduler
   admin panel, states)                                 (reminders,
        │                                                daily mailing)
   SQLAlchemy (async) ──> PostgreSQL (clients, bookings, services)
        │
   optional: CalDAV · AccuWeather · OpenAI  (off by default)
```

## Project structure

| Path | What it is |
|---|---|
| `app.py` | Entry point — starts polling, seeds the DB, launches the scheduler |
| `loader.py` | Bot, Dispatcher, Redis storage, scheduler, logging |
| `handlers/` | Replies to messages and button taps |
| `handlers/admins/` | Admin panel (slots, services, mailing) |
| `handlers/schedulers/` | Background jobs: reminders, daily mailing, weather |
| `utils/db_api/` | Database: models and queries |
| `utils/caldav_func.py` | Calendar integration (optional) |
| `data/config.py`, `.env.example` | Settings and feature flags |
| `tests/` | Unit tests (pure logic, no DB) |

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

CI (GitHub Actions) compiles the project and runs the tests on every push and pull request.

## Notes & limitations

- **Long-polling only.** The old webhook / mini-app mode was removed as unfinished.
- `media/price/` and `media/portfolio/` start empty — add your own pictures, or upload them through the admin menu.
- Optional integrations need their own services (a Radicale server, an AccuWeather key, an OpenAI key). Leave their flags off and everything else still works.
- This started as a personal project; some handlers are still rough. Issues and PRs are welcome — see [CONTRIBUTING](CONTRIBUTING.md).

## License

[MIT](LICENSE).
