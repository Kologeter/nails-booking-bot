"""Инициализация общих объектов: бот, диспетчер, Redis-хранилище FSM, планировщик, логирование."""

import logging
import os
from datetime import datetime

import pytz
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.redis import RedisStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from colorama import Fore, Style

from data import config

ENVIRONMENT = os.getenv("ENVIRONMENT", "development")  # 'development' или 'production'
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

moscow_tz = pytz.timezone("Europe/Moscow")


class MoscowTimeFormatter(logging.Formatter):
    def formatTime(self, record: logging.LogRecord, datefmt: str | None = None) -> str:
        dt = datetime.fromtimestamp(record.created, moscow_tz)
        return dt.strftime(datefmt or "%Y-%m-%d %H:%M:%S")


class ColorFormatter(logging.Formatter):
    LEVEL_COLORS = {
        "DEBUG": Fore.BLUE,
        "INFO": Fore.GREEN,
        "WARNING": Fore.YELLOW,
        "ERROR": Fore.RED,
        "CRITICAL": Fore.RED + Style.BRIGHT,
    }
    RESET = Style.RESET_ALL

    def format(self, record: logging.LogRecord) -> str:
        log_color = self.LEVEL_COLORS.get(record.levelname, "")
        record.msg = f"{log_color}{record.msg}{self.RESET}"
        return super().format(record)


def setup_logger() -> logging.Logger:
    logger = logging.getLogger("app_logger")
    logger.setLevel(LOG_LEVEL)
    logger.handlers.clear()

    formatter = MoscowTimeFormatter("[%(asctime)s] %(levelname)s %(message)s")
    color_formatter = ColorFormatter("[%(asctime)s] %(levelname)s %(message)s")

    # Настройка для разработки
    if ENVIRONMENT == "development":
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(color_formatter)
        logger.addHandler(console_handler)

    # Настройка для продакшна
    elif ENVIRONMENT == "production":
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(color_formatter)
        stream_handler.setLevel(logging.INFO)
        logger.addHandler(stream_handler)

    file_handler = logging.FileHandler("logs.txt", mode="a", encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)
    logger.addHandler(file_handler)

    return logger


logger = setup_logger()

session = AiohttpSession()
# bot = Bot(config.BOT_TOKEN, session=session, parse_mode='HTML')
bot = Bot(config.BOT_TOKEN, session=session, default=DefaultBotProperties(parse_mode="HTML"))

# dp = Dispatcher()
# dp.include_router(form_router)

REDIS_URL = os.getenv("REDIS_URL")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_DB = os.getenv("REDIS_DB")

REDIS_URL = f"redis://{REDIS_URL}:{REDIS_PORT}/{REDIS_DB}"

# Настройка MongoDB FSM Storage
# client = AsyncIOMotorClient(MONGO_URI)
storage = RedisStorage.from_url(REDIS_URL)

dp = Dispatcher(bot=bot, storage=storage)

# Единый планировщик на весь проект (напоминания, прощания, ежедневная рассылка).
# Импортируется из loader в db_quick_commands и schedulers, чтобы не плодить экземпляры.
scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
