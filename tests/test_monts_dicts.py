"""Тесты чистой логики работы с месяцами/днями/слотами времени.

Без БД и сети — проверяют справочники и формат слотов.
Асинхронные функции вызываются через asyncio.run, отдельный плагин не нужен.
"""

import asyncio
from datetime import datetime

from handlers import monts_dicts as md

MONTHS_RU = [
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
]
MONTHS_EN = [
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
]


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


def test_month_eng_rus_round_trip_full():
    # Полный круг по всем 12 месяцам: en -> ru -> en
    for en in MONTHS_EN:
        ru = run(md.month_eng_to_rus(en))
        assert ru in MONTHS_RU
        assert run(md.month_rus_to_eng(ru)) == en


def test_month_get_digit_spec_zero_padded():
    # «spec» — двузначный формат с ведущим нулём
    assert run(md.month_get_digit_spec("january")) == "01"
    assert run(md.month_get_digit_spec("september")) == "09"
    assert run(md.month_get_digit_spec("october")) == "10"
    assert run(md.month_get_digit_spec("нет")) is None


def test_month_get_digit_no_padding():
    # обычный формат — без ведущего нуля
    assert run(md.month_get_digit("january")) == "1"
    assert run(md.month_get_digit("september")) == "9"
    assert run(md.month_get_digit("december")) == "12"


def test_digit_to_month_round_trip():
    # for_admin_manual: '01'..'12' -> english; fromdigit_to_months: '1'..'12' -> English
    assert run(md.for_admin_manual("01")) == "january"
    assert run(md.for_admin_manual(1)) is None  # ждёт строку с ведущим нулём
    assert run(md.fromdigit_to_months("1")) == "January"
    assert run(md.fromdigit_to_months(12)) == "December"  # f"{i}" приводит int к строке


def test_get_num_rus_month():
    assert run(md.get_num_rus_month("января")) == "1"
    assert run(md.get_num_rus_month("декабря")) == "12"
    assert run(md.get_num_rus_month("нет")) is None


def test_month_dict_eng_returns_twelve():
    eng = run(md.month_dict_eng("months_eng"))
    rus = run(md.month_dict_eng("months_rus"))
    assert eng == MONTHS_EN
    assert len(rus) == 12
    assert all("🗓️" in name for name in rus)
