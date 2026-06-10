from loader import logger

import pytz
# from aiogram.utils.keyboard import InlineKeyboardBuilder
# from loader import logger
#
# from handlers.monts_dicts import current_month
# from handlers.schedulers.tech_func import greetings, transfer_books_lines_to_arcive
# from handlers.schedulers.weather import weather
from handlers.users.mailing import mailing_reminder
from loader import scheduler

moscow_tz = pytz.timezone('Europe/Moscow')

# Ежедневная рассылка-напоминание о записи на завтра (13:00 МСК) на общий планировщик
scheduler.add_job(mailing_reminder, 'cron', day_of_week='mon-sun', hour=13, minute=00, end_date='2030-10-13', jitter=10)