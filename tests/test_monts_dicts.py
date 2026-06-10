"""Тесты чистой логики работы с месяцами/днями/слотами времени.

Без БД и сети — проверяют справочники и формат слотов.
Асинхронные функции вызываются через asyncio.run, отдельный плагин не нужен.
"""
import asyncio
from datetime import datetime

from handlers import monts_dicts as md


def run(coro):
    return asyncio.run(coro)


def test_buts_list_count_and_order():
    slots = run(md.buts_list())
    assert slots[0] == "8:00"
    assert "23:30" in slots
    assert len(slots) == len(set(slots))  # без дубликатов


def test_buts_list_slots_are_valid_time():
    # Каждый слот парсится как время; нормализованный вид совпадает с дополнением нулём слева
    for slot in run(md.buts_list()):
        parsed = datetime.strptime(slot, "%H:%M")
        assert parsed.strftime("%H:%M") == slot.zfill(5)


def test_translate_month():
    assert run(md.translate_month("May")) == "мая"
    assert run(md.translate_month("December")) == "декабря"
    assert run(md.translate_month("Unknown")) is None


def test_month_rus_to_eng_digit():
    assert run(md.month_rus_to_eng_digit("января")) == "01"
    assert run(md.month_rus_to_eng_digit("декабря")) == "12"
    assert run(md.month_rus_to_eng_digit("нет такого")) is None


def test_month_eng_rus_round_trip():
    assert run(md.month_eng_to_rus("january")) == "января"
    assert run(md.month_rus_to_eng("января")) == "january"


def test_weekday_translate():
    assert run(md.weekday_translate("Monday")) == "Понедельник"
    assert run(md.weekday_translate("Sunday")) == "Воскресенье"
    assert run(md.weekday_translate("Funday")) is None


def test_months_i():
    assert run(md.months_i()) == list(range(1, 13))
