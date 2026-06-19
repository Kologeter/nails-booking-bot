"""Минимальное окружение, чтобы модули проекта импортировались в тестах.

Загрузка `loader`/`data.config` требует базовых переменных окружения
(токен, параметры БД/Redis). Реальные подключения при импорте не создаются —
движок БД и пул Redis ленивые, так что тестам не нужны живые сервисы.
"""

import os

_DEFAULTS = {
    "BOT_TOKEN": "123456789:REPLACE_WITH_BOT_TOKEN",
    "HOST": "localhost",
    "PORT": "5432",
    "USER": "postgres",
    "PASSWORD": "postgres",
    "DATABASE": "nails_bot",
    "SCHEMA": "public",
    "REDIS_URL": "localhost",
    "REDIS_PORT": "6379",
    "REDIS_DB": "0",
    "LOG_LEVEL": "INFO",
    "ENVIRONMENT": "development",
}

for _key, _value in _DEFAULTS.items():
    os.environ.setdefault(_key, _value)
