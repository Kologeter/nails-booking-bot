# Architecture

Краткий разбор того, как устроен бот: слои, жизненный цикл апдейта, фоновые задачи,
модель данных и опциональные интеграции. Диаграммы — в Mermaid (GitHub рендерит их прямо в `.md`).

## Обзор

Бот работает в режиме **long-polling**: `app.py` поднимает aiogram `Dispatcher`, сидирует
БД и стартует единый планировщик. Запросы проходят через роутеры-хендлеры, состояние диалога
(шаги записи) хранится в Redis (aiogram FSM), данные — в PostgreSQL через async SQLAlchemy.
Опциональные интеграции (календарь, погода, ИИ) спрятаны за флагами `ENABLE_*` и по умолчанию
выключены — ядро работает только с токеном бота, PostgreSQL и Redis.

## Компоненты

```mermaid
flowchart TD
    U["Клиент / Админ в Telegram"] -->|long polling| DP["aiogram Dispatcher"]
    DP --> R["Routers и Handlers<br/>(commands, states, admin)"]
    R -->|шаги диалога| RD[("Redis<br/>FSM-состояния")]
    R --> API["utils/db_api<br/>async SQLAlchemy"]
    API --> PG[("PostgreSQL<br/>users, books, archive, options")]
    SCH["APScheduler<br/>(единый планировщик)"] -->|напоминания · рассылка · архив| R

    R -.->|ENABLE_CALDAV| CAL["CalDAV / Radicale"]
    R -.->|ENABLE_WEATHER| ACC["AccuWeather"]
    R -.->|ENABLE_AI| AI["OpenAI"]
```

Пунктирные стрелки — опциональные интеграции за флагами.

## Жизненный цикл апдейта

1. Telegram отдаёт апдейт по long-polling → aiogram `Dispatcher`.
2. `Dispatcher` находит подходящий роутер/хендлер (фильтры по тексту, callback-данным, состоянию FSM).
3. Хендлер читает/пишет шаг диалога в Redis (`FSMContext`).
4. Бизнес-операции идут через `utils/db_api` (async-сессии SQLAlchemy) в PostgreSQL.
5. При создании записи в общий `APScheduler` ставятся задачи-напоминания.
6. Хендлер отвечает пользователю сообщением/клавиатурой.

## Сценарий записи

```mermaid
sequenceDiagram
    actor C as Клиент
    participant B as Бот (aiogram)
    participant R as Redis (FSM)
    participant DB as PostgreSQL
    participant S as APScheduler

    C->>B: /start → «Записаться»
    B->>DB: список активных услуг
    B-->>C: выбор услуги → месяца → дня → времени
    C->>B: выбор слота
    B->>R: сохранить шаг FSM
    B->>DB: проверить, что слот свободен
    C->>B: подтвердить
    B->>DB: создать запись (Books)
    B->>S: запланировать напоминания (за день / за час)
    B-->>C: «Запись подтверждена ✅»
```

## Фоновые задачи (APScheduler)

Единый экземпляр планировщика создаётся в `loader.py` и переиспользуется в `db_quick_commands`
и `schedulers`, чтобы не плодить параллельные планировщики:

- **Напоминание за день** — ежедневная рассылка клиентам с записью на завтра.
- **Напоминание за час** — перед визитом (при `ENABLE_WEATHER` добавляется прогноз).
- **Прощание** — благодарность после визита.
- **Архивирование** — перенос прошедших записей в `archive_new`.

После рестарта `set_reminders_and_goodbye()` восстанавливает задачи для будущих записей.

## Модель данных

```mermaid
erDiagram
    users ||--o{ books : "делает"
    users {
        bigint id PK
        text   name
        text   phone
        bool   blacklist_status
        bool   year_results
    }
    books {
        int      id PK
        datetime date
        bigint   user_id FK
        text     service_type
        uuid     event_uid
    }
    servicetype {
        int    id PK
        string name
        int    price
    }
    archive_new {
        int      id PK
        datetime time
        bigint   user_id
        string   service_type
    }
    options {
        int    id PK
        string name
        bool   status
    }
    props {
        int    id PK
        string name
        string options
    }
```

`props` хранит настройки салона (ID админов, локация, приветствие и т.п.) в формате «ключ → строка».

## Опциональные интеграции

Включаются флагами в `.env` (`data/config.py` читает их через `_flag`):

| Флаг | Что добавляет | Внешний сервис |
|---|---|---|
| `ENABLE_CALDAV` | выгрузка каждой записи в календарь | сервер CalDAV (например, Radicale) |
| `ENABLE_WEATHER` | прогноз в напоминании «за час» | AccuWeather API |
| `ENABLE_AI` | советы/идеи дизайна | OpenAI API |

С выключенными флагами соответствующий код не вызывается, и ядро (запись + напоминания)
полностью работоспособно.

## Качество кода

- **Ruff** — линтер + форматтер (конфиг в `pyproject.toml`), прогоняется в pre-commit и CI.
- **Mypy** — проверка типов на курируемом «чистом» ядре (`[tool.mypy].files`); типизация
  расширяется модуль за модулем.
- **Pytest** — юнит-тесты чистой логики (даты/слоты/флаги) без БД и сети.

## Roadmap / технический долг

Проект начинался как рабочий хобби-бот; осознанный технический долг задокументирован в
[KNOWN_ISSUES.md](../KNOWN_ISSUES.md):

- Разбить god-объекты (`db_quick_commands.py` ~1700 строк, `states.py` ~1600 строк) на
  repository/service-слои.
- Расширить строгую типизацию на слой хендлеров и БД.
- Добавить интеграционные тесты с моками БД поверх юнит-тестов чистой логики.
- Постепенно закрыть `F821`-находки, вскрытые статическим анализом в легаси-ветках.
