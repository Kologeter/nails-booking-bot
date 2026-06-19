from datetime import datetime

from loader import logger


async def buts_list() -> list[str]:
    buts = [
        "8:00",
        "8:30",
        "9:00",
        "9:30",
        "10:00",
        "10:30",
        "11:00",
        "11:30",
        "12:00",
        "12:30",
        "13:00",
        "13:30",
        "14:00",
        "14:30",
        "15:00",
        "15:30",
        "16:00",
        "16:30",
        "17:00",
        "17:30",
        "18:00",
        "18:30",
        "19:00",
        "19:30",
        "20:00",
        "20:30",
        "21:00",
        "21:30",
        "22:00",
        "22:30",
        "23:00",
        "23:30",
        "00:00",
    ]
    return buts


async def get_weekday(month_names_rus, day):
    month_name_digit = await month_rus_to_eng_digit(month_names_rus)
    logger.debug(f"month_name_digit {month_name_digit}\nday {day}")
    # if month_name_digit == '01':
    #   ans = datetime(datetime.now().year + 1, int(month_name_digit), int(day))
    # else:
    ans = datetime(datetime.now().year, int(month_name_digit), int(day))
    weekday_eng = ans.strftime("%A")
    weekday = await weekday_translate(weekday_eng)
    return weekday


async def get_weekday_for_next_year(month_names_rus, day):
    month_name_digit = await month_rus_to_eng_digit(month_names_rus)
    logger.debug(f"month_name_digit {month_name_digit}")
    if month_name_digit == "01" or month_name_digit == "12":
        ans = datetime(datetime.now().year + 1, int(month_name_digit), int(day))
    else:
        ans = datetime(datetime.now().year, int(month_name_digit), int(day))
    weekday_eng = ans.strftime("%A")
    weekday = await weekday_translate(weekday_eng)
    return weekday


async def month_dict_eng(var: str) -> list[str]:
    if var == "months_eng":
        months = [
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
    elif var == "months_rus":
        months = [
            "🗓️ Январь",
            "🗓️ Февраль",
            "🗓️ Март",
            "🗓️ Апрель",
            "🗓️ Май",
            "🗓️ Июнь",
            "🗓️ Июль",
            "🗓️ Август",
            "🗓️ Сентябрь",
            "🗓️ Октябрь",
            "🗓️ Ноябрь",
            "🗓️ Декабрь",
        ]
    return months


async def month_get_digit_spec(month: str) -> str | None:
    output = {
        "january": "01",
        "february": "02",
        "march": "03",
        "april": "04",
        "may": "05",
        "june": "06",
        "july": "07",
        "august": "08",
        "september": "09",
        "october": "10",
        "november": "11",
        "december": "12",
    }
    get_month = output.get(month)
    return get_month


async def for_admin_manual(i: str | int) -> str | None:
    output = {
        "01": "january",
        "02": "february",
        "03": "march",
        "04": "april",
        "05": "may",
        "06": "june",
        "07": "july",
        "08": "august",
        "09": "september",
        "10": "october",
        "11": "november",
        "12": "december",
    }
    get_month = output.get(f"{i}")
    return get_month


async def weekday_translate(weekday: str) -> str | None:
    output = {
        "Sunday": "Воскресенье",
        "Monday": "Понедельник",
        "Tuesday": "Вторник",
        "Wednesday": "Среда",
        "Thursday": "Четверг",
        "Friday": "Пятница",
        "Saturday": "Суббота",
    }
    get_w = output.get(weekday)
    return get_w


async def month_get_digit(month: str) -> str | None:
    output = {
        "january": "1",
        "february": "2",
        "march": "3",
        "april": "4",
        "may": "5",
        "june": "6",
        "july": "7",
        "august": "8",
        "september": "9",
        "october": "10",
        "november": "11",
        "december": "12",
    }
    get_month = output.get(month)
    return get_month


async def fromdigit_to_months(i: str | int) -> str | None:
    output = {
        "1": "January",
        "2": "February",
        "3": "March",
        "4": "April",
        "5": "May",
        "6": "June",
        "7": "July",
        "8": "August",
        "9": "September",
        "10": "October",
        "11": "November",
        "12": "December",
    }
    get_month = output.get(f"{i}")
    return get_month


async def translate_month(month_name: str) -> str | None:
    logger.debug(f"async def tr_month {month_name}")
    output = {
        "January": "января",
        "February": "февраля",
        "March": "марта",
        "April": "апреля",
        "May": "мая",
        "June": "июня",
        "July": "июля",
        "August": "августа",
        "September": "сентября",
        "October": "октября",
        "November": "ноября",
        "December": "декабря",
    }
    get_month = output.get(month_name)
    return get_month


async def month_rus_to_eng_digit(month_name: str) -> str | None:
    logger.debug(f"month_name {month_name}")
    output = {
        "января": "01",
        "февраля": "02",
        "марта": "03",
        "апреля": "04",
        "мая": "05",
        "июня": "06",
        "июля": "07",
        "августа": "08",
        "сентября": "09",
        "октября": "10",
        "ноября": "11",
        "декабря": "12",
    }
    get_month = output.get(month_name)
    return get_month


async def month_rus_to_eng(month_name: str) -> str | None:
    output = {
        "января": "january",
        "февраля": "february",
        "марта": "march",
        "апреля": "april",
        "мая": "may",
        "июня": "june",
        "июля": "july",
        "августа": "august",
        "сентября": "september",
        "октября": "october",
        "ноября": "november",
        "декабря": "december",
    }
    get_month = output.get(month_name)
    return get_month


async def month_eng_to_rus(month_name: str) -> str | None:
    output = {
        "january": "января",
        "february": "февраля",
        "march": "марта",
        "april": "апреля",
        "may": "мая",
        "june": "июня",
        "july": "июля",
        "august": "августа",
        "september": "сентября",
        "october": "октября",
        "november": "ноября",
        "december": "декабря",
    }
    get_month = output.get(month_name)
    return get_month


async def get_num_rus_month(month_name: str) -> str | None:
    output = {
        "января": "1",
        "февраля": "2",
        "марта": "3",
        "апреля": "4",
        "мая": "5",
        "июня": "6",
        "июля": "7",
        "августа": "8",
        "сентября": "9",
        "октября": "10",
        "ноября": "11",
        "декабря": "12",
    }
    get_month = output.get(month_name)
    return get_month


async def months_i() -> list[int]:
    return [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
