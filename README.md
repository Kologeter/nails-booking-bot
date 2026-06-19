# 💅 Nail Salon Booking Bot

[Русская версия](README.ru.md)

[![CI](https://github.com/Kologeter/nails-booking-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/Kologeter/nails-booking-bot/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![mypy](https://img.shields.io/badge/mypy-checked-blue)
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

## Engineering highlights

- **Fully async** — aiogram 3, SQLAlchemy 2 async sessions, Redis-backed FSM for multi-step booking dialogs.
- **Single scheduler** — one APScheduler instance (reminders, daily mailing, archiving) reused across modules; jobs are restored after a restart.
- **Optional integrations behind flags** — CalDAV, AccuWeather and OpenAI are gated by `ENABLE_*`; the core runs on just a bot token + PostgreSQL + Redis.
- **Quality gates** — `ruff` (lint + format), `mypy` on a typed core, `pytest` with coverage, all wired into pre-commit and CI.
- **One-command setup** — `docker compose up` brings up Postgres, Redis and the bot together.
- **Honest about debt** — issues surfaced by static analysis are tracked in [KNOWN_ISSUES.md](KNOWN_ISSUES.md) rather than hidden.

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

```mermaid
flowchart TD
    U["Client / Admin in Telegram"] -->|long polling| DP["aiogram Dispatcher"]
    DP --> R["Routers & Handlers<br/>(commands, states, admin)"]
    R -->|dialog steps| RD[("Redis<br/>FSM state")]
    R --> API["utils/db_api<br/>async SQLAlchemy"]
    API --> PG[("PostgreSQL<br/>users, books, archive, options")]
    SCH["APScheduler"] -->|reminders · mailing · archive| R

    R -.->|ENABLE_CALDAV| CAL["CalDAV / Radicale"]
    R -.->|ENABLE_WEATHER| ACC["AccuWeather"]
    R -.->|ENABLE_AI| AI["OpenAI"]
```

> Request lifecycle, the booking-flow sequence diagram and the data model are in
> **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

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

## Tests & quality

```bash
pip install -r requirements-dev.txt
pre-commit install          # ruff lint + format on every commit
make check                  # ruff + ruff-format + mypy + pytest (same as CI)
```

- `ruff check` / `ruff format` — linting & formatting (config in `pyproject.toml`)
- `mypy` — type-checks the typed core (`[tool.mypy].files`)
- `pytest --cov` — unit tests for the pure date / slot / flag logic

CI (GitHub Actions) runs **lint + type-check** and the **test suite** on every push and pull request.

## Notes & limitations

- **Long-polling only.** The old webhook / mini-app mode was removed as unfinished.
- `media/price/` and `media/portfolio/` start empty — add your own pictures, or upload them through the admin menu.
- Optional integrations need their own services (a Radicale server, an AccuWeather key, an OpenAI key). Leave their flags off and everything else still works.
- This started as a personal project; some handlers are still rough. Issues and PRs are welcome — see [CONTRIBUTING](CONTRIBUTING.md).

## License

[MIT](LICENSE).
