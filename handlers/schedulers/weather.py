import datetime
import json
import os, requests

import aiohttp

from loader import logger
# from utils.db_api.db_quick_commands import get_location_db
from datetime import timedelta


async def weather(req_time, location):
    token_accu = str(os.getenv('TOKEN_ACCU'))
    key_location = await code_location(location)
    if not key_location:
        return None
    url_weather = f'http://dataservice.accuweather.com/forecasts/v1/hourly/12hour/{key_location}' \
                  f'?apikey={token_accu}&language=ru&metric=True'
    async with aiohttp.ClientSession() as session:
        response = await session.get(url_weather, headers={"APIKey": token_accu})
        json_data = await response.json()
    # AccuWeather при ошибке (исчерпан лимит/неверный ключ) возвращает dict, а не список прогнозов
    if not isinstance(json_data, list):
        logger.warning(f'AccuWeather вернул не список (вероятно ошибка/лимит): {json_data}')
        return None
    temp_value_start = phrase_start = temp_value_end = phrase_end = None
    for key in json_data:
        dirty_time = ''.join(str(key.get('DateTime')).split('+')[0])
        time_object = datetime.datetime.strptime(dirty_time, '%Y-%m-%dT%H:%M:%S')
        if (req_time + timedelta(hours=1)).hour == time_object.hour:
            temp_value_start = key.get('Temperature').get('Value')
            phrase_start = key.get('IconPhrase')
        elif (req_time + timedelta(hours=2)).hour == time_object.hour:
            temp_value_end = key.get('Temperature').get('Value')
            phrase_end = key.get('IconPhrase')
    if None in (temp_value_start, phrase_start, temp_value_end, phrase_end):
        logger.warning('AccuWeather: не нашлось прогноза на нужные часы')
        return None
    weather_temp_mes_start, weather_preciption_start, weather_temp_mes_end = await text_for_mailing(temp_value_start, phrase_start, temp_value_end, phrase_end)
    return weather_temp_mes_start, weather_preciption_start, weather_temp_mes_end
    # data_json = json_data[0]
    # temperature_now = data_json.get('Temperature').get('Value')
    # logger.debug(f'temperature_mintemperature_min {temperature_now}')
    # dirty_time = data_json.get('DateTime')
    # time_object = datetime.datetime.strptime(dirty_time, '%Y-%m-%dT%H:%M:%S')
    # time = time_object.strftime('%H:%M')
    # temperature_max = json_data['DailyForecasts']['Temperature']['Maximum']['Value']
    # precipitation = data_json['DailyForecasts']['Day']['IconPhrase']
    # logger.debug(f'dict_weather {Temperature}')
    # dict_weather['сейчас'] = {'temp': json_data[0]['Temperature']['Value'], 'sky': json_data[0]['IconPhrase']}
    # for i in range(len(json_data)):
    #     time = 'через' + str(i) + 'ч'
    #     dict_weather[time] = {'temp': json_data[i]['Temperature']['Value'], 'sky': json_data[i]['IconPhrase']}
    # return temperature_now, precipitation

async def code_location(location):
    # get_loc = await get_location_db()
    if location is None or not location.options:
        logger.warning('Локация мастера не задана — погода недоступна')
        return None
    parts = location.options.split(', ')
    if len(parts) < 2:
        logger.warning(f'Некорректная локация мастера: {location.options}')
        return None
    latitude, longitude = parts[0], parts[1]
    logger.debug(f'get_loc {latitude},{longitude}')
    token_accu = str(os.getenv('TOKEN_ACCU'))
    url_location_key = f'https://dataservice.accuweather.com/locations/v1/cities/geoposition/search.json?q={latitude},{longitude}&apikey={token_accu}&language=ru'
    async with aiohttp.ClientSession() as session:
        resp_loc = await session.get(url_location_key)
        # resp_loc.json()
        # json_data = await json.loads(resp_loc..text)
        # logger.debug(f'json_data {await resp_loc.json()}')
        code = await resp_loc.json()
        code = code.get('Key')
        return code

async def text_for_mailing(temperature_now, precipition, temperature_end, phrase_end):
    '''
    Сначала погода на прихолд клиента
    '''
    if temperature_now < -8:
        weather_temp_mes_start = f'Сейчас на улице 😬 🌡️{temperature_now}°C. Лучше одеться теплее 🧣'
    elif temperature_now > 23:
        weather_temp_mes_start = f'Сейчас на улице 🔥 🌡️{temperature_now}°C, жарко, будьте аккуратнее.'
    else:
        weather_temp_mes_start = f'Сейчас на улице 🌡️{temperature_now}°C'
    if 'снег' in str(precipition).lower():
        weather_preciption_start = f'И не забудь шапку, будет {str(precipition).lower()}❄'
    elif 'дождь' in str(precipition).lower():
        weather_preciption_start = f'И не забудьте взять зонт 🌂. Будет дождь 🌧️'
    else:
        weather_preciption_start = f'{str(precipition).lower()}'
    '''
    Погода на уход клиента
    '''
    if temperature_end < -8:
        weather_temp_mes_end = f'А к концу сеанса будет холодно 🥶, ожидается 🌡️ {temperature_end}.'
    elif temperature_end > 23:
        weather_temp_mes_end = f'А к концу сеанса ожидается 🌡️ {temperature_end}. Жарко'
    else:
        weather_temp_mes_end = f'А к концу сеанса ожидается 🌡️ {temperature_end} {phrase_end}'
    logger.debug(f'weather_temp_mes_end {weather_temp_mes_end}')
    return weather_temp_mes_start, weather_preciption_start, weather_temp_mes_end