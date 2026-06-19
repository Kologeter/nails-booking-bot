# 💅 Бот записи в маникюрный салон

[English version](README.md)

[![CI](https://github.com/Kologeter/nails-booking-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/Kologeter/nails-booking-bot/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![mypy](https://img.shields.io/badge/mypy-checked-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

Telegram-бот, через который маникюрный салон принимает записи прямо в чате. Клиент записывается в пару нажатий, а владелец ведёт всё расписание из того же бота — без звонков и бумажной тетради.

> **Статус проекта:** рабочий любительский проект, приведённый в порядок для публикации. Работает в режиме **long-polling**. Календарь, погода и ИИ — опциональны и по умолчанию выключены.

## Возможности

**Ядро** (нужны только токен бота, PostgreSQL и Redis):
- Запись: услуга → день → время.
- Просмотр и отмена своих записей; напоминания за день и за час.
- Прайс, портфолио и адрес салона со ссылкой на карту.
- **Панель админа:** клиенты сегодня/завтра, открытие/закрытие слотов, услуги и цены, ручная запись клиента, рассылка, чёрный список, загрузка фото прайса/портфолио.

**Опционально** (каждое включается флагом в `.env`):
- `ENABLE_CALDAV` — выгрузка каждой записи в CalDAV-календарь (например, Radicale).
- `ENABLE_WEATHER` — прогноз AccuWeather в напоминании «за час».
- `ENABLE_AI` — советы по уходу и идеи дизайна через OpenAI.

## Технологии

aiogram 3 (long polling) · PostgreSQL + SQLAlchemy 2 (async) · Redis (состояния FSM) · APScheduler (напоминания и ежедневная рассылка) · Docker.

## Инженерные акценты

- **Полностью асинхронный** — aiogram 3, async-сессии SQLAlchemy 2, FSM на Redis для многошаговых диалогов записи.
- **Единый планировщик** — один экземпляр APScheduler (напоминания, рассылка, архивирование) переиспользуется между модулями; задачи восстанавливаются после рестарта.
- **Опциональные интеграции за флагами** — CalDAV, AccuWeather и OpenAI включаются через `ENABLE_*`; ядро работает на токене бота + PostgreSQL + Redis.
- **Контроль качества** — `ruff` (линт + формат), `mypy` на типизированном ядре, `pytest` с покрытием; всё в pre-commit и CI.
- **Запуск одной командой** — `docker compose up` поднимает Postgres, Redis и бота вместе.
- **Честно о долге** — находки статического анализа отслеживаются в [KNOWN_ISSUES.md](KNOWN_ISSUES.md), а не прячутся.

## Быстрый старт

### Вариант 1 — Docker (рекомендуется)

Поднимает PostgreSQL, Redis и бота одной командой.

```bash
git clone <ссылка-на-репозиторий>
cd nails-booking-bot
cp .env.example .env
# В .env заполните блок «Telegram» (BOT_TOKEN, ADMINS_ID, ADMIN_CHAT_ID, MASTER_ID).
# Хосты БД и Redis внутри compose подставляются автоматически.
docker compose up --build
```

Откройте бота в Telegram и отправьте `/start`.

### Вариант 2 — Локально

Нужны свои запущенные PostgreSQL и Redis.

```bash
git clone <ссылка-на-репозиторий>
cd nails-booking-bot
pip install -r requirements.txt
cp .env.example .env          # заполните BOT_TOKEN + подключение к БД/Redis
python app.py
```

При первом запуске бот сам создаёт таблицы и наполняет настройки по умолчанию.

> Токен — у [@BotFather](https://t.me/BotFather); свой Telegram ID — у [@userinfobot](https://t.me/userinfobot). Все переменные прокомментированы в `.env.example`.

## Архитектура

```mermaid
flowchart TD
    U["Клиент / Админ в Telegram"] -->|long polling| DP["aiogram Dispatcher"]
    DP --> R["Routers и Handlers<br/>(commands, states, admin)"]
    R -->|шаги диалога| RD[("Redis<br/>FSM-состояния")]
    R --> API["utils/db_api<br/>async SQLAlchemy"]
    API --> PG[("PostgreSQL<br/>users, books, archive, options")]
    SCH["APScheduler"] -->|напоминания · рассылка · архив| R

    R -.->|ENABLE_CALDAV| CAL["CalDAV / Radicale"]
    R -.->|ENABLE_WEATHER| ACC["AccuWeather"]
    R -.->|ENABLE_AI| AI["OpenAI"]
```

> Жизненный цикл апдейта, sequence-диаграмма записи и модель данных — в
> **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

## Структура проекта

| Путь | Что это |
|---|---|
| `app.py` | Точка входа — запуск polling, сидирование БД, старт планировщика |
| `loader.py` | Bot, Dispatcher, хранилище Redis, планировщик, логирование |
| `handlers/` | Ответы на сообщения и нажатия кнопок |
| `handlers/admins/` | Панель админа (слоты, услуги, рассылки) |
| `handlers/schedulers/` | Фоновые задачи: напоминания, ежедневная рассылка, погода |
| `utils/db_api/` | База данных: модели и запросы |
| `utils/caldav_func.py` | Интеграция с календарём (опционально) |
| `data/config.py`, `.env.example` | Настройки и флаги фич |
| `tests/` | Юнит-тесты (чистая логика, без БД) |

## Тесты и качество

```bash
pip install -r requirements-dev.txt
pre-commit install          # ruff линт + формат на каждый коммит
make check                  # ruff + ruff-format + mypy + pytest (как в CI)
```

- `ruff check` / `ruff format` — линтинг и форматирование (конфиг в `pyproject.toml`)
- `mypy` — проверка типов на типизированном ядре (`[tool.mypy].files`)
- `pytest --cov` — юнит-тесты чистой логики дат / слотов / флагов

CI (GitHub Actions) на каждый push и pull request прогоняет **линт + проверку типов** и **тесты**.

## Примечания и ограничения

- **Только long-polling.** Старый режим webhook / мини-аппа удалён как недоделанный.
- Папки `media/price/` и `media/portfolio/` изначально пустые — положите свои картинки или загрузите через меню админа.
- Опциональным интеграциям нужны свои сервисы (сервер Radicale, ключ AccuWeather, ключ OpenAI). Оставьте флаги выключенными — остальное работает.
- Проект начинался как личный, часть хендлеров ещё сыровата. Issues и PR приветствуются — см. [CONTRIBUTING](CONTRIBUTING.md).

## Лицензия

[MIT](LICENSE).
