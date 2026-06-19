# Known issues

Этот проект начинался как рабочий хобби-бот. При подготовке к публикации в него добавлены
`ruff` и `mypy` — и статический анализ закономерно вскрыл несколько **пре-существующих**
дефектов в легаси- и опциональных ветках кода (часть из них раньше маскировалась
`from ... import *`).

Они **задокументированы здесь и точечно отключены** через `[tool.ruff.lint.per-file-ignores]`
в `pyproject.toml` — то есть не спрятаны, а отслеживаются. Сознательно **не правятся вслепую**:
большинство лежит в редко вызываемых/мёртвых ветках, а корректная проверка требует живого
окружения (PostgreSQL + Redis + Telegram), которого нет в CI. Это осознанный технический долг,
а не «зелёный CI любой ценой». Постепенно расчищается (см. [CONTRIBUTING](CONTRIBUTING.md) →
good first issues).

## Undefined names (`F821`)

Функции/переменные, которые код вызывает, но которые нигде не определены (или не импортированы) —
вызов такой ветки приведёт к `NameError`. Все они находятся в неосновных путях.

| Файл | Строка | Имя | Суть |
|---|---|---|---|
| `handlers/admins/admin_text_commands.py` | 246 | `get_active_books_qnt` | функция-агрегатор статистики не реализована |
| `handlers/schedulers/tech_func.py` | 86, 259, 269 | `select_prop`, `select_but`, `select_servicetypes` | не импортированы из `db_quick_commands` (есть там) |
| `handlers/schedulers/tech_func.py` | 194 | `clean_line_day_by_id_day` | не импортирована (определена в `db_quick_commands`) |
| `handlers/states.py` | 1311, 1329 | `get_table_for_delete`, `commit_delete_windows_admin` | хелперы удаления слотов не реализованы |
| `handlers/states.py` | 1621 | `user` | переменная не инициализирована до использования |
| `handlers/states.py` | 1730 | `e` | обращение к `e` вне блока `except ... as e` |
| `utils/db_api/db_quick_commands.py` | 148 | `stmt` | `turn_on_off_booking`: `stmt` не определён |
| `utils/db_api/db_quick_commands.py` | 1096, 1108 | `user` | `add_time_user`/`add_date_user`: `user` не выбран из БД |
| `utils/db_api/db_quick_commands.py` | 1237 | `add_line_day_in_archive` | не импортирована (определена в `text_user_handle`) |
| `utils/caldav_func.py` | 484, 575, 576 | `username`, `password` | не определены в области видимости функции |
| `utils/caldav_func.py` | 552, 557 | `cal` | объект календаря не инициализирован |

> `tech_func` и часть `db_quick_commands` — это «починка одним импортом», но она **меняет
> поведение непротестированного пути** (гарантированный `NameError` → реальный вызов), поэтому
> отложена до прогона с живой БД.

## Прочие замечания линтера (точечно отключены)

| Правило | Файл | Суть |
|---|---|---|
| `E722` bare-except | `handlers/schedulers/tech_func.py:81` | голый `except:` рекурсивно перезапускает геокодер — нужен не сужающий except, а устранение рекурсии |
| `SIM115` | `handlers/operations_status.py:100` | файл фото для AI-запроса открывается без контекст-менеджера (утечка дескриптора); фикс требует аккуратной переработки `FormData` |
| `F811` redefinition | `handlers/states.py:656,1262,1760` | дублирующиеся определения хендлеров/имён — кандидаты на удаление |
| `F811` redefinition | `utils/caldav_func.py:11,22` | повторные импорты `datetime`/`Calendar` |
| `UP031` | `utils/caldav_func.py:247,253` | устаревший `%`-формат строк |

## Архитектурный долг (вне объёма текущей итерации)

- **God-объекты:** `utils/db_api/db_quick_commands.py` (~1700 строк) и `handlers/states.py`
  (~1600 строк) совмещают слишком много ответственности — просятся в разбиение на
  repository/service-слои.
- **Типизация** включена строго только на курируемом ядре (`pyproject.toml` → `[tool.mypy].files`);
  расширяется модуль за модулем.
- **Тесты** покрывают чистую логику (даты/слоты) без БД; интеграционные тесты с моками — следующий шаг.
