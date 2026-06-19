import json
import os
import random
import time
import typing
from collections.abc import Awaitable
from datetime import datetime
from pathlib import Path
from typing import Any

import aiohttp
from aiogram import F, Router, types
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from aiogram.utils.media_group import MediaGroupBuilder

# from handlers.states import UserStates
# from pathlib import Path
from data import config
from data.config import admins_id
from get_path import get_path_to_ics_files
from handlers.admin_record_user import Admin_record_manual, admin_record_user
from handlers.chanel import send_telegram
from handlers.commands import UserStates, keyboard_for_click
from handlers.filters import Blacklist_record, Cst, List_changer
from handlers.monts_dicts import buts_list, translate_month, weekday_translate
from handlers.operations_status import typying
from handlers.schedulers.tech_func import admin_dates_delete_place, admin_dates_time_schedule, greetings
from loader import bot, dp, logger, storage
from utils.caldav_func import add_event
from utils.db_api.db_quick_commands import (
    add_to_blacklist,
    change_opt_status,
    data_base_book_user,
    data_base_month,
    delete_data_autobook,
    delete_date_book,
    delete_id_awaiting_users,
    delete_space,
    get_location_db,
    get_name_service,
    out_from_blacklist,
    record_canceletion,
    record_data_autobook,
    record_message_nameid,
    record_user_id_message_id_to_autobook,
    reg_service_type,
    register_client_by_admin,
    select_autobook_records,
    select_but,
    select_date,
    select_day_time_and_users,
    select_day_without_time_and_users,
    select_days_db,
    select_free_spaces,
    select_free_spaces_with_time,
    select_option,
    select_options,
    select_servicetypes,
    select_user,
    select_users,
    select_users_from_awaiting_users,
    set_block_status_user,
    update_user,
)

states_router = Router()
list_changer = List_changer()

# locale.setlocale(
#     category=locale.LC_ALL,
#     locale="Russian"  # Note: do not use "de_DE" as it doesn't work
# )

"""                                     МОДУЛЬ РАСПОЗНОВАНИЯ И РЕДАКТИРОВАНИЯ НОГТЕЙ              """


# async def send_image_to_nails_ai(id, username, name, phone, file_name, photo_name, idea, random_status):
#     async with aiohttp.ClientSession() as session:
#         url = "https://ai.example.com/upload_image/"
#         params = {
#             "user_id": id,
#             "username": username,
#             'name': name,
#             'phone': phone,
#             "prompt": idea,
#             "random": random_status,
#             'referer': 'example.com'
#         }
#         logger.debug(f'file_name {file_name}')
#         # files = {"photo": (
#         # photo_name, open(file_name, "rb"), "image/png")}
#         data = aiohttp.FormData()
#         files = {
#             'photo': open(file_name, "rb")
#         }
#
#         data.add_field('photo',
#                        files['photo'],
#                        filename=photo_name,
#                        content_type='image/png')
#
#         # Добавление параметров в тело запроса
#         for key, value in params.items():
#             data.add_field(key, str(value))
#         async with session.post(url, data=data) as response:
#             response_cargo = await response.json()
#             logger.debug(f'response_cargo {response_cargo}')
#             photo_name_response = response_cargo.get('photo_name')
#             # photo_url = await get_image(id, username, photo_name_response)
#             photo_url = f"https://ai.example.com/image/{photo_name_response}"
#             image_from_url = URLInputFile(photo_url)
#             return response_cargo, image_from_url
#             # await bot.send_photo(id, image_from_url, caption=str(response_cargo), reply_markup=builder.as_markup())
#             # logger.debug(response_cargo)
#
#
# async def get_image(id, usernamem, image_name):
#     async with aiohttp.ClientSession() as session:
#         url = f"https://ai.example.com/image/{image_name}"
#         async with session.get(url) as response:
#             response_cargo = await response.json()
#             logger.debug(response_cargo)
#
#
# """                                       КОНЦЕ МОУДЛЯ                                                             """
#
#
# @dp.message(F.text == '🌟Anastasi AI🌟 [debug_mode]')
# async def greet_ai(message: types.Message, state: FSMContext):
#     buttons = []
#     logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} обратился к Anastasi AI')
#     buttons.append([types.InlineKeyboardButton(text=f'Случайный дизайн ❓', callback_data=f'ai_random'),
#                    types.InlineKeyboardButton(text='ИИдея 🤔', callback_data='ai_idea'),
#                     types.InlineKeyboardButton(text='Завершить 🛑', callback_data='cancel')])
#     keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
#     await message.answer('Привет! Я виртуальный помощник Anastasi-nail AI🤖\n\n'
#                          'Я могу сгенерировать дизайн для ваших ногтей прямо на ваше фото руки. '
#                          'Сейчас мы подберем вам классный маникюр💅🏻 \n\nДля начала пришлите мне фото вашей руки.\n',
#                          # '<b>Случайный дизайн ❓</b>. На ваше фото будет сгенерирован случайная идея для маникюра\n'
#                          # '<b>Идея 🤔</b>. Напишите мне свой вариант дизайна маникюра и мы примерим его под вашу руку.',
#                          callback_data=keyboard)
#     # await state.set_state(UserStates.mode_ai)
#     await state.set_state(UserStates.photo_to_ai)
#
#
#
# @dp.message(UserStates.photo_to_ai)
# async def photo_to_ai(message: types.Message, state: FSMContext):
#     # queue = asyncio.Queue(maxsize=1)
#     # url_buttons = []
#     # buttons = []
#     if message.photo:
#         logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} загрузил свое фото')
#         photo_name = f'{message.from_user.id}_{datetime.now().date()}_{str(str(datetime.now().time().replace()).split(".")[0]).replace(":", "-")}.png'
#         file_name = Path('users_photo', photo_name)
#         # file_name = f'../users_photo/{photo_name}'
#         await bot.download(message.photo[-1], destination=file_name)
#         builder = InlineKeyboardBuilder()
#         builder.button(text=f'Случайный дизайн ❓', callback_data=f'ai_random')
#         builder.button(text='ИИдея 💡', callback_data='ai_idea')
#         builder.button(text=f'Завершить 🛑', callback_data=f'cancel')
#         builder.adjust(1)
#         # buttons.append([types.InlineKeyboardButton(text=f'Случайный дизайн ❓', callback_data=f'ai_random'),
#         #                 types.InlineKeyboardButton(text='Идея 🤔', callback_data='ai_idea')])
#         # keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
#         await message.answer(
#             'Отлично! А тпепрь давайте выберем режим работы\n\n'
#             '<b>Случайный дизайн ❓</b>. На ваше фото будет сгенерирован случайная идея для маникюра\n'
#             '<b>Идея 💡</b>. Напишите мне свой вариант дизайна маникюра и я примерю его под вашу руку.',
#             reply_markup=builder.as_markup())
#         await state.set_state(UserStates.mode_ai)
#         json_data = {'photo_name': photo_name,
#                      'file_name': file_name}
#         await state.update_data(mode_ai=json_data)
#         # files_name = await ai_nails_segmentation(file_name, photo_name, prompt='нежный синий матовый маникюр')
#         # if queue.full() is not True:
#         #     await queue.put(files_name)
#         # else:
#         #     await message.answer('Сервер перегружен. Попробуйте позднее')
#         #     await state.clear()  # А может убрать?
#         #     return
#         # logger.debug(f'files_names {files_name}')
#         # file_fsi = FSInputFile(files_name)
#         # await message.answer_photo(file_fsi)
#         '''Для отправки нескольких фото (нужен словарь)'''
#         # media_group = MediaGroupBuilder(caption=f'Описание:')
#         # for file in files_name:
#         #     # url, caption = data.get('url'), data.get('revised_prompt')
#         #     file_fsi = FSInputFile(Path('users_photo', file))
#         #     media_group.add_photo(media=file_fsi)
#         #     # url_buttons.append(url)
#         # # logger.debug(f'total {datas}')
#         # return await bot.send_media_group(message.from_user.id, media_group.build())
#         # # await message.answer(datas)
#         # # await state.set_state(UserStates.transfer_photo_to_ai)
#
#     else:
#         logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} нарушил требование загрузить фото')
#         builder = InlineKeyboardBuilder()
#         builder.button(text=f'Завершить 🛑', callback_data=f'cancel')
#         await message.answer('Сфотографируйте, пожалуйста, ваши ногти 💅🏻 и отправьте фото боту или нажмите отменить, чтобы завершить взаимодействие с ИИ')
#         return
#
# @dp.callback_query(F.data.startswith('ai_'), UserStates.mode_ai)
# async def ai_choose_mode(message: types.CallbackQuery, state: FSMContext):
#     data = await state.get_data()
#     photo_name = data['mode_ai'].get('photo_name')
#     file_name = data['mode_ai'].get('file_name')
#     if message.data.split('_')[1] == 'random':
#         facts_nail = ['Ногти состоят из четырех основных частей: матрицы, ногтевой пластины, ногтевой постели и кожи '
#                       'вокруг ногтя (включая кутикулу). Клетки ногтей состоят из белка, называемого кератином, такого же, как в волосах. '
#                       'Матрица, видимая на ногте как бледный полумесяц (лунула), играет важную роль в росте ногтей',
# 'Ногти растут примерно на 0,1 миллиметра в день, что составляет около 3-4 миллиметров в месяц. Однако скорость роста может меняться: '
# 'ногти растут быстрее днем и летом. Кроме того, ногти на больших пальцах руки растут быстрее, а у мужчин они растут быстрее, чем у женщин. Мизинец растет медленнее всех остальных ногтей.',
# 'На самом деле ногти не продолжают расти после смерти. Это оптическая иллюзия, вызванная сокращением кожи у основания ногтей, так как организм больше не подкачивает жидкости в ткани.',
#                       'Цвет ногтей может изменяться в зависимости от состояния здоровья. Например, бледные ногти могут указывать на анемию, а желтые могут быть связаны с проблемами печени. Кроме того, ногти могут менять цвет из-за курения или употребления краски для ногтей.']
#         mes_props = await message.message.answer(f'Идет редактирование. Пожалуйста, подождите...\n\n{facts_nail[random.randint(0, len(facts_nail)-1)]}')
#         logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} выбрал случайный режим генерации дизайна')
#         prompts = ['яркий фиолетовый маникюр', 'яркий серый маникюр с узором', 'французский маникюр', 'матовый зеленый маникюр',
#                    'матовый черный маникюр', 'матовый розовый маникюр', "нюдовый маникюр", "френч", "глянцевый розовый маникюр",
#                    "матовый сиреневый маникюр"]
#         random_digit = random.randint(0, len(prompts)-1)
#         # user_prop = await select_user(message.from_user.id)
#         response_cargo, photo_url = await send_image_to_nails_ai(message.from_user.id, message.from_user.username, message.from_user.full_name, 'user_prop.phone', file_name, photo_name, idea=prompts[random_digit], random_status=True)
#         await bot.delete_message(message.from_user.id, mes_props.message_id) #удаление сообщения о "идет редактирование..."
#         builder = InlineKeyboardBuilder()
#         builder.button(text=f'Случайный дизайн ❓', callback_data=f'ai_random')
#         builder.button(text=f'ИИдея💡', callback_data=f'ai_idea')
#         await message.message.answer_photo(photo_url, caption=str(response_cargo), reply_markup=builder.as_markup())
#     elif message.data.split('_')[1] == 'idea':
#         logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} выбрал мануальный режим маникюра')
#         await message.message.answer('Отлично! Введите свою идею для маникюра/педикюра. Например "Белый матовый маникюр"')
#         await state.set_state(UserStates.idea_to_ai)
#
# @dp.message(UserStates.idea_to_ai)
# async def idea_to_ai_func(message: types.Message, state: FSMContext):
#     logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} идея: {message.text}')
#     facts_nail = ['Ногти состоят из четырех основных частей: матрицы, ногтевой пластины, ногтевой постели и кожи '
#                   'вокруг ногтя (включая кутикулу). Клетки ногтей состоят из белка, называемого кератином, такого же, как в волосах. '
#                   'Матрица, видимая на ногте как бледный полумесяц (лунула), играет важную роль в росте ногтей',
#                   'Ногти растут примерно на 0,1 миллиметра в день, что составляет около 3-4 миллиметров в месяц. Однако скорость роста может меняться: '
#                   'ногти растут быстрее днем и летом. Кроме того, ногти на больших пальцах руки растут быстрее, а у мужчин они растут быстрее, чем у женщин. Мизинец растет медленнее всех остальных ногтей.',
#                   'На самом деле ногти не продолжают расти после смерти. Это оптическая иллюзия, вызванная сокращением кожи у основания ногтей, так как организм больше не подкачивает жидкости в ткани.',
#                   'Цвет ногтей может изменяться в зависимости от состояния здоровья. Например, бледные ногти могут указывать на анемию, а желтые могут быть связаны с проблемами печени. Кроме того, ногти могут менять цвет из-за курения или употребления краски для ногтей.']
#     await message.delete()
#     mes_props = await message.answer(
#         f'Идет редактирование. Пожалуйста, подождите...\n\n{facts_nail[random.randint(0, len(facts_nail)-1)]}')
#     data = await state.get_data()
#     photo_name = data['mode_ai'].get('photo_name')
#     file_name = data['mode_ai'].get('file_name')
#     idea = message.text
#     # user_prop = await select_user(message.from_user.id)
#     response_cargo, photo_url = await send_image_to_nails_ai(message.from_user.id, message.from_user.username, message.from_user.full_name,
#                                  'user_prop.phone', file_name, photo_name, idea=idea, random_status=False)
#     await bot.delete_message(message.from_user.id, mes_props.message_id)  # удаление сообщения о "идет редактирование..."
#     builder = InlineKeyboardBuilder()
#     builder.button(text=f'Случайный дизайн ❓', callback_data=f'ai_random')
#     builder.button(text=f'ИИдея💡', callback_data=f'ai_idea')
#     await message.answer_photo(photo_url, caption=str(response_cargo), reply_markup=builder.as_markup())


@states_router.callback_query(F.data.startswith("delUser"))
@states_router.callback_query(F.data.startswith("a_w"))  # ЭТОТ СТЕЙТ ДЛЯ ТАБЛИЦЫ
async def countorclen(message: types.CallbackQuery, state: FSMContext):
    builder = InlineKeyboardBuilder()
    month_dig, buttons = message.data.split(";")[1], []
    if message.data.startswith("a_w"):
        keyboard = await admin_dates_time_schedule(int(month_dig), False)
        message_props = await message.message.answer("Выберите слот", reply_markup=keyboard)
        await state.set_state(
            UserStates.continue_or_clen
        )  # Лень переименовывать стейт, поэтому такое название. Здесь ID сообщения
        await state.update_data(continue_or_clean=message_props.message_id)
        # await state.set_state(
        #     Admin_record_manual.delete_opt)  # Лень переименовывать стейт, поэтому такое название. Здесь ID сообщения
        # await state.update_data(delete_opt=message_props.message_id)
    elif message.data.startswith("delUser"):
        keyboard = await admin_dates_delete_place(int(month_dig))
        message_props = await message.message.answer("Выберите слот", reply_markup=keyboard)
        await state.set_state(
            Admin_record_manual.delete_opt
        )  # Лень переименовывать стейт, поэтому такое название. Здесь ID сообщения
        await state.update_data(delete_opt=message_props.message_id)
    # if message.data.startswith('a_w'):
    # await state.set_state(Admin_record_manual.delete_opt) #Лень переименовывать стейт, поэтому такое название. Здесь ID сообщения
    # await state.update_data(delete_opt=message_props.message_id)


#


@admin_record_user.callback_query(F.data.startswith("delUserTime"))  # Для записи через reply message
async def rec_manual(message: types.CallbackQuery, state: FSMContext):
    date = message.data.split(";")[1]  # date_obj.strftime('%Y-%m-%d')
    datetime_info = datetime.strptime(date, "%Y-%m-%d")
    get_data = await state.get_data()
    id_mes_choosing_day = get_data["delete_opt"]

    await bot.delete_message(message.from_user.id, int(id_mes_choosing_day))
    # await bot.delete_message(message.from_user.id, int(id_user_mes))  # удаление сообщения от пользователя
    # data = {'day': day, 'table_name': table_name, 'windows_quantity': int(message.text), 'id_mes': id_user_mes}
    # data = {'date': datetime_info, 'id_mes': id_user_mes, 'service': service}
    # datetime_info = datetime.strptime(date, '%Y-%m-%d')
    # data = json.dumps(data)
    # await state.update_data(day=data)
    time_oclock_exist = await select_day_without_time_and_users(datetime_info)
    all_places, books = await select_day_time_and_users(datetime_info)
    logger.debug(f"time_oclock_exist {time_oclock_exist}")
    for admin in await admins_id():
        if message.from_user.id == admin:
            # buts = []
            builder = InlineKeyboardBuilder()
            for time, book in zip(all_places, books):
                if time in time_oclock_exist:
                    builder.button(text=f"⚠️ 🕓{time} {book.fullname}", callback_data=f"del_adm;{time};{book.user_id}")
                else:
                    builder.button(text=f"🕓{time}", callback_data=f"del_adm;{time};none")
            # builder.button(text='Отменить', callback_data='cancel')
            builder.adjust(2)
            builder.row(types.InlineKeyboardButton(text="Отменить", callback_data="cancel"))
            # key = types.InlineKeyboardMarkup(inline_keyboard=builder)
            await bot.send_message(
                admin,
                f"Выберите актуальное время <b>{datetime_info.strftime('%d %B')}</b>",
                reply_markup=builder.as_markup(),
            )
            # await state.clear()
    await state.set_state(Admin_record_manual.admtime_delete)
    await state.update_data(admtime_delete={"date": date})


@admin_record_user.callback_query(F.data.startswith("del_adm"))
async def adm_time(message: types.CallbackQuery, state: FSMContext):
    get_data = await state.get_data()
    data = get_data["admtime_delete"]
    date = data.get("date")
    logger.debug(f"date {date}")
    date = datetime.strptime(date, "%Y-%m-%d")
    time_clock = message.data.split(";")[1]
    user_id = message.data.split(";")[2]
    time_obj = datetime.strptime(time_clock, "%H:%M").time()
    date_combine = datetime.combine(date, time_obj)
    # user_prop = await select_user(user_id)
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Подтвердить", callback_data=f"enddelete;{user_id}")
    builder.button(text="❌ Отменить", callback_data="cancel")
    if user_id != "none":
        user = await select_user(int(user_id))
        await message.message.edit_text(
            f"<b>Внимание!</b> На данное место записан {user.username} {user.phone}. Удалить запись?",
            reply_markup=builder.as_markup(),
        )
    else:
        await message.message.edit_text(
            f"Удалить место на {date_combine.strftime('%d %B %Y в %H:%M')}?", reply_markup=builder.as_markup()
        )
    await state.set_state(Admin_record_manual.confirm_delete)
    await state.update_data(confirm_delete={"date": date_combine.strftime("%Y-%m-%d %H:%M:%S")})


@states_router.callback_query(F.data.startswith("enddelete"))
async def end_delete(message: types.CallbackQuery, state: FSMContext):
    await message.message.delete()
    data = await state.get_data()
    date = data["confirm_delete"]
    date = date.get("date")
    date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    if message.data.split(";")[1] != "none":
        user_id = int(message.data.split(";")[1])
        if await delete_date_book(date, user_id):
            await message.message.answer(f"Место на {date.strftime('%d %B на %H:%M')} успешно удалено")
            await bot.send_message(
                user_id,
                f"{await greetings()}\n\nВаша запись на {date.strftime('%d %B на %H:%M')} была удалена администратором "
                f"@{message.from_user.username}",
            )
    else:
        await delete_date_book(date, None)
        await message.message.answer(f"Место на {date.strftime('%d %B на %H:%M')} успешно удалено")
        # await send_telegram(f'Место на {date.strftime("%d %B на %H:%M")} успешно удалено')


@states_router.callback_query(F.data.startswith("a_c"))
async def continue_or_clean(message: types.CallbackQuery, state: FSMContext):
    """
    Принимаются значения от выбора месяца админом. По типу 8 октября (среда).

    :param date: "%Y-%m-%d"
    """
    date = message.data.split(";")[1]
    logger.debug(f'date в "a_c" {date}')
    # table = await get_table_for_delete(table_name)
    exist_day_or_no = await select_but(date)
    if exist_day_or_no:
        message_id = await message.message.answer("Введите сколько мест необходимо <b>добавить</b>")
    else:
        message_id = await message.message.answer("Введите количество клиентов в день")
    data_send = {"date": date, "id_mes": message_id.message_id}
    # data = json.loads(data)
    await state.set_state(UserStates.day)
    await state.update_data(day=data_send)


# @states_router.message(UserStates.but_quantity)  # admin добавление окон
# @states_router.callback_query(F.data == 'back_admin_choose_time')
# async def enter_day(message: types.Message, state: FSMContext):
#     if str(message.text).isdigit() is False:
#         await message.answer('Значение должно быть числом!')
#         return
#     await state.update_data(but_quantity=message.text)
#     now_year, buttons = datetime.now().year, []
#     table = await state.get_data()
#     data = table['day']
#     data = json.loads(data)
#     day, table_name = data.get('day'), data.get('table_name')
#     # table_name = table['continue_or_clen']
#     action = table['continue_or_clen_delete']
#     month_name_in = await month_get_digit(table_name)
#     logger.debug(f'month_name_in {month_name_in}')
#     month_range = monthrange(now_year, int(month_name_in))
#     logger.debug(f'MONTH_NAME in {month_range}')
#     table = await get_table_for_delete(table_name)
#     exist_days = await select_days_db(table)
#     logger.debug(f'exist_days {exist_days}')
#     if action == 'windows_delete':
#         if exist_days == []:
#             for i in range(1, month_range[1] + 1):
#                 month_name_digit = await month_get_digit_spec(table_name)
#                 ans = datetime(datetime.now().year, int(month_name_digit), i)
#                 weekday_eng = ans.strftime("%A")
#                 weekday = await weekday_translate(weekday_eng)
#                 buttons.append([types.InlineKeyboardButton(text=f'🗓️ {str(i)} {table_name} {weekday}',
#                                                            callback_data=f'{str(i)}')])
#         else:
#             for i in range(1, month_range[1]+1):
#                 if i not in exist_days:
#                     month_name_digit = await month_get_digit_spec(table_name)
#                     ans = datetime(datetime.now().year, int(month_name_digit), i)
#                     weekday_eng = ans.strftime("%A")
#                     weekday = await weekday_translate(weekday_eng)
#                     buttons.append([types.InlineKeyboardButton(text=f'🗓️ {str(i)} {table_name} {weekday}',
#                                                                callback_data=f'{str(i)}')])
#     else:
#         for day in range(1, month_range[1]+1):
#             month_name_digit = await month_get_digit_spec(table_name)
#             ans = datetime(datetime.now().year, int(month_name_digit), day)
#             weekday_eng = ans.strftime("%A")
#             weekday = await weekday_translate(weekday_eng)
#             buttons.append([types.InlineKeyboardButton(text=f'{str(day)} {table_name} {weekday} (заполнено)',
#                                                        callback_data=f'{str(day)}')])
#     buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])
#     keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
#     mes_id_choose_date = await message.answer('Выберите дату', reply_markup=keyboard)
#     data = {'day': day, 'table_name': table_name, 'id_mes': mes_id_choose_date.message_id}
#     await state.set_state(UserStates.day)
#     await state.update_data(day=data)


@states_router.message(UserStates.day)  # admin добавление дня
async def but_quantity(message: types.Message, state: FSMContext):
    # await message.message.delete()
    data = await state.get_data()
    data_json = data["day"]
    # id_mes_choosing_day, id_user_mes, date = data_json.get('id_mes'), message.message_id, data_json.get('date')
    id_mes_choosing_day = data_json["id_mes"]
    date = data_json["date"]
    if not message.text or not message.text.isdigit():
        await message.answer("Введите число — сколько клиентов в день.")
        return
    id_user_mes = message.message_id
    await bot.delete_message(message.from_user.id, int(id_mes_choosing_day))
    await bot.delete_message(message.from_user.id, int(id_user_mes))  # удаление сообщения от пользователя
    data = {"date": date, "windows_quantity": int(message.text), "id_mes": id_user_mes}
    datetime_info = datetime.strptime(date, "%Y-%m-%d")
    data = json.dumps(data)
    await state.update_data(day=data)
    logger.debug(f"datetime_info {datetime_info}")
    time_oclock_exist = await select_day_without_time_and_users(datetime_info)
    # all_places, books = await select_day_time_and_users(datetime_info)
    # all_places = await select_day_time_and_users(datetime_info)
    logger.debug(f"time_oclock_exist {time_oclock_exist}")
    buttons_list = await buts_list()
    for admin in await admins_id():
        if message.from_user.id == admin:
            # buts = []
            builder = InlineKeyboardBuilder()
            for time_but in buttons_list:
                # builder.button()
                # for time, book in zip(all_places, books):
                time_norm = datetime.strptime(time_but, "%H:%M").strftime("%H:%M")
                if time_norm in time_oclock_exist:
                    users_info = await select_date(datetime_info)
                    # day_info, users = await select_day_time_and_users(datetime_info)
                    for user_info in users_info:
                        if user_info.date.strftime("%H:%M") == time_norm:
                            builder.button(text=f"⚠️ 🕓{time_but} {user_info.fullname}", callback_data=f"{time_but}")
                else:
                    builder.button(text=f"🕓{time_but}", callback_data=f"{time_but}")
            # if time_oclock_exist == []:
            #     for time in buttons_list:
            #         builder.button(text=f'🕓 {time}', callback_data=f'{time}')
            # builder.button(text='Отменить', callback_data='cancel')
            builder.adjust(2)
            builder.row(types.InlineKeyboardButton(text="Отменить", callback_data="cancel"))
            # key = types.InlineKeyboardMarkup(inline_keyboard=builder)
            await bot.send_message(
                admin,
                f"Выберите актуальное время <b>{datetime_info.strftime('%B %d')}</b>",
                reply_markup=builder.as_markup(),
            )
            # await state.clear()
            await state.set_state(UserStates.but)
            await state.update_data(but=1)


@states_router.callback_query(UserStates.but, F.data.regexp(r"^\d{1,2}:\d{2}$"))  # admin 2
async def butt(message: types.CallbackQuery, state: FSMContext):
    states = await state.get_data()
    # quantity = states['but_quantity']  # количество окон
    but = states["but"]  # итерация, которая зависит от количества окон
    day_json = states["day"]  # день, который рассматривается
    mes_target_id = states["continue_or_clean"]
    day_json = json.loads(day_json)
    logger.debug(f"day_json {day_json}")
    date_str = day_json.get("date")
    id_mes_choosing_day = day_json.get("id_mes")
    quantity = day_json.get("windows_quantity")
    date = datetime.strptime(date_str, "%Y-%m-%d")
    while int(but) <= int(quantity):  # проверяю количество запрашиваемых окон с количеством уже внесенных окон
        if int(but) == int(quantity):
            await message.answer(f"{date.strftime('%B %d')} заполнено")
            await message.message.delete()
            keyboard = await admin_dates_time_schedule(date.month, False)
            try:
                await bot.edit_message_text(
                    chat_id=message.from_user.id, text="Выберите дату", message_id=mes_target_id, reply_markup=keyboard
                )
            except Exception as e:
                logger.debug(e)
            # await state.clear()
        logger.debug(f"callback data {message.data}")
        # qun_but = await state.get_data()
        # for button in qun_but['but_quantity']:j
        #     await add_but_in_But(int(but), str(message.data))
        # await data_base_month(str(message.data), table_name, int(day), int(but))
        date_str = datetime(
            date.year, date.month, date.day, int(message.data.split(":")[0]), int(message.data.split(":")[1])
        )
        date_str = date_str.strftime("%Y-%m-%d %H:%M")
        await data_base_month(date_str, message.from_user.id)
        await message.answer(f"Добавлено {but} из {quantity}")
        await state.update_data(but=int(but) + 1)
        break
    # logger.debug(f'tablename {table_name1}')
    logger.debug(f"\nmes_id {id_mes_choosing_day}\n")


@states_router.callback_query(F.data.startswith("m_c"))
# @states_router.callback_query(Choosing_month_filter.filter(F.back == 'no'))
async def choosing_month_new_ver(message: types.CallbackQuery, state: FSMContext):
    data, quantity_target_service_type, general_quantity_req_places = await state.get_data(), 0, 0
    date, buttons = message.data.split(";")[1], []
    back_flag = message.data.split(";")[2]
    logger.info(f"Клиент id {message.from_user.id} @{message.from_user.username} выбрал дату {date}")

    redis_prop = storage.redis
    # json_obj = {'message_id': message_sent.message_id, 'name_service': name, 'price_service': price, 'manual': manual}
    # redis_prop.set(f"message_id:{message_sent.message_id}:name", message.from_user.first_name)
    data = await redis_prop.get(f"user_id:{message.from_user.id}")
    logger.debug(f"data_redis {data}")
    if not data:
        logger.info(f"Проблема с data_redis {data}")
        await message.message.answer("Сессия записи устарела. Начните запись заново, нажав «✍🏻Записаться».")
        return
    data = json.loads(data)
    name, price, manual, message_id = (
        data.get("name_service"),
        data.get("price_service"),
        data.get("manual"),
        data.get("message_id"),
    )

    # logger.debug(f'name {name} price {price} manual {}')

    # appointments_collection = client[DB_NAME]["appointments"]
    # appointments = await appointments_collection.find({'user_id': message.from_user.id}).to_list()
    # if not appointments:
    #     await message.answer("У вас нет записей.")
    # else:
    #     text = "Ваши записи:\n"
    #     for appointment in appointments:
    #         # text += f"- {appointment['date']}: {appointment['service']}\n"
    #         message_id, name, price, manual = appointment['message_id'], appointment['name_service'], appointment['price_service'], appointment['manual']
    # await message.answer(text)
    # message_id = data['choosing_month']
    # logger.debug(f'messs_idid {message_id}')
    # message_id, name, price, manual = int(message_id.get('message_id')), message_id.get('name_service'), message_id.get('price_service'), message_id.get('manual')
    # logger.debug(f'messs_idid {message_id}\ndate {date}')
    days_with_time = await select_free_spaces_with_time(date)
    logger.debug(f"days_with_time {days_with_time}")
    now_dt = datetime.now()
    days_with_time = [d for d in days_with_time if d > now_dt]
    for date in days_with_time:
        # date_with_time = date.strftime('%Y %d %B %A %H:%M')
        buttons.append(
            [types.InlineKeyboardButton(text=f"🕒 {date.strftime('%H:%M')}", callback_data=f"preconf;{date};back")]
        )
    buttons.append(
        [
            types.InlineKeyboardButton(
                text="⬅️ Назад", callback_data=Cst(name=name, price=price, manual=False, action="back_months").pack()
            ),
            types.InlineKeyboardButton(text="Отменить", callback_data="cancel"),
        ]
    )
    # if buttons == []:
    #     await message.message.answer('Запись на данный день недоступна :(', show_alert=True)
    #     return
    """
    Ниже идет перебор мест, согласно пропорциям в услугах
    """
    logger.debug(f"general_quantity_places {general_quantity_req_places}")
    # if buttons == []:
    #     await bot.edit_message_text('Извините, но все окна заняты :(. Как только освободится какое-либо окно, '
    #                                  'бот вам сообщит', chat_id=message.from_user.id, message_id=int(message_id))
    #     sticker_status = await select_option(2)
    #     # logger.debug(f'sticker_status {sticker_status}')
    #     if sticker_status.status is True:
    #         await message.message.answer_sticker(r'CAACAgQAAxkBAAEKg2JlKDPkFGk4XcPrn7tA4W3014EcAQACfQADzjkIDSgZQLclD7jiMAQ')
    #     if await check_active_books(message.from_user.id) is False:
    #         await add_awaiting(message)
    #     await state.clear()
    #     # awaiting_users = await select_users_from_awaiting_users()
    #     # for user in awaiting_users:
    #     return
    # buttons.append([types.InlineKeyboardButton(text='⬅️ Назад', callback_data='back_months')])
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await bot.edit_message_text(
        "Выберите дату", chat_id=str(message.from_user.id), message_id=str(message_id), reply_markup=keyboard
    )
    # cargo_for_choosing_month = {'table_name': table_name, 'manual': manual} #манул нужен, если админ кого-то записывает
    await state.set_state(UserStates.choosing_month_duble)
    # await state.update_data(choosing_month_duble=table_name)
    # await state.set_state(UserStates.date)
    try:
        # name, price = callback_data.name, callback_data.price
        # await state.update_data(date=f'{name};{price};{manual}')
        logger.debug(f"name {name}\nprice {price}")
    except Exception as e:
        logger.debug(f"exception in service_type cargo {e}")


@states_router.callback_query(F.data.startswith("preconf"))
async def time(callback_query: types.CallbackQuery, state: FSMContext):
    date_with_time = callback_query.data.split(";")[1]
    logger.info(
        f"Пользователь {callback_query.from_user.id} @{callback_query.from_user.username} {callback_query.from_user.full_name}"
        f" выбрал время {date_with_time}"
    )
    logger.debug(f"mes_data {callback_query.data}")
    # await callback_query.message.answer(date_with_time)
    # return
    # if callback_query.data.split(';')[2]:
    # date_with_time = datetime.strptime(date_with_time, '%Y-%m-%d %H:%M:%S')
    # '2024-10-08 10:00:00'
    # date_with_time = datetime.strptime(date_with_time, '%Y %d %B %A %H:%M')
    today = datetime.today()
    logger.debug(f"today.month {today.month}")
    # month_name = today.replace(month=9 + 1)
    # month_name = await fromdigit_to_months(today.month + 1)
    #     message_id, name, price, manual = message_id.get('message_id'), message_id.get('name_service'), message_id.get('price_service'), message_id.get('manual')
    await state.update_data(time=callback_query.data)

    redis_prop = storage.redis
    date = datetime.strptime(date_with_time, "%Y-%m-%d %H:%M:%S")
    data = await redis_prop.get(f"user_id:{callback_query.from_user.id}")
    if not data:
        await callback_query.message.answer("Сессия записи устарела. Начните запись заново, нажав «✍🏻Записаться».")
        return
    data = json.loads(data)
    name_service, price, manual, message_id = (
        data.get("name_service"),
        data.get("price_service"),
        data.get("manual"),
        data.get("message_id"),
    )
    data["name_service"] = name_service
    data["price_service"] = price
    data["manual"] = manual
    data["message_id"] = message_id
    data["date"] = date.strftime("%Y-%m-%d %H:%M:%S")
    await redis_prop.set(f"user_id:{callback_query.from_user.id}", json.dumps(data))
    day, month_usr, week = (
        date.strftime("%d"),
        await translate_month(date.strftime("%B")),
        await weekday_translate(date.strftime("%A")),
    )
    await callback_query.message.edit_text(
        f"Ты желаешь записаться на\n\n<b>{name_service}</b>"
        f"\n\n<b>🗓️{day} {month_usr}\n📅{week}\n🕑{date.strftime('%H:%M')}"
        f"</b>\n\nВсе верно?",
        reply_markup=await keyboard_for_click(date),
    )


@states_router.callback_query(Cst.filter())
@states_router.callback_query(Cst.filter(F.action == "back_months"))
async def choosing_servicetype(message: types.CallbackQuery, callback_data: Cst, state: FSMContext):
    name, price, manual = callback_data.name, callback_data.price, callback_data.manual
    logger.info(f"Клиент id {message.from_user.id} @{message.from_user.username} выбрал {name}")
    redis_prop = storage.redis
    buttons = []
    dates = []
    ban_next_month = await select_option(5)
    logger.debug(f"ban_next_month {ban_next_month.status}")
    slots = await select_free_spaces(ban_next_month.status)
    logger.debug(f"slots {slots}")
    for slot in slots:
        logger.debug(f"slot {slot}")
        date_str = slot.strftime("%d %B %A")
        if date_str not in dates:
            dates.append(date_str)
            slot_callback = slot.strftime("%Y %d %B %A")
            day, month_usr, week = (
                slot.strftime("%d"),
                await translate_month(slot.strftime("%B")),
                await weekday_translate(slot.strftime("%A")),
            )
            # buttons.append([types.InlineKeyboardButton(text=f'🗓️ {date_str}', callback_data=Choosing_month_filter(name=slot,
            #                                                                                        back='no').pack())])
            buttons.append(
                [
                    types.InlineKeyboardButton(
                        text=f"🗓️ {day} {month_usr} {week}", callback_data=f"m_c;{slot_callback};no"
                    )
                ]
            )

    if buttons == []:
        logger.info(f"Клиент id {message.from_user.id} @{message.from_user.username} не получил окна, так как их нет")
        await message.message.answer("Извините, свободных мест нет. Попробуйте, пожалуйста, позднее")
        return
    # buttons.append([types.InlineKeyboardButton(text='Текущий месяц', callback_data=Choosing_month_filter(name='now',
    #                                                                                               back='no').pack())])
    # buttons.append([types.InlineKeyboardButton(text='Следующий месяц', callback_data=Choosing_month_filter(name='next',
    #                                                                                                 back='no').pack())])
    # buttons.append([types.InlineKeyboardButton(text='Выбрать месяц', callback_data=Choosing_month_filter(name='opt',
    #                                                                                               back='no').pack())])
    buttons.append(
        [
            types.InlineKeyboardButton(text="⬅️ Назад", callback_data="stepmonth_back_service"),
            types.InlineKeyboardButton(text="Отменить", callback_data="cancel"),
        ]
    )
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)

    # Проверка на необходимость обновления сообщения
    if message.message.text != "Выберите дату" or message.message.reply_markup != keyboard:
        message_sent = await message.message.edit_text("Выберите дату", reply_markup=keyboard)
    else:
        message_sent = message.message

    json_obj = {"message_id": message_sent.message_id, "name_service": name, "price_service": price, "manual": manual}
    await redis_prop.set(f"user_id:{message.from_user.id}", json.dumps(json_obj))
    # message_sent = await message.message.edit_text(f"Выберите дату", reply_markup=keyboard)
    # json_obj = {'message_id': message_sent.message_id, 'name_service': name, 'price_service': price, 'manual': manual}
    # await redis_prop.set(f"user_id:{message.from_user.id}", json.dumps(json_obj))

    # appointments_collection = client[DB_NAME]["appointments"]
    # await appointments_collection.insert_one(json_obj)
    logger.debug(f"jsonnn_objj {json_obj}")
    await state.set_state(UserStates.choosing_month)
    # await state.update_data(choosing_month=json_obj)


@states_router.callback_query(F.data.startswith("books"))
async def my_callback_foo(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.delete()
    builder = InlineKeyboardBuilder()
    date = callback.data.split(";")[1]
    date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    service = await get_name_service(date, callback.from_user.id)
    # keyboard = types.InlineKeyboardMarkup(inline_keyboard=[[types.InlineKeyboardButton(text='🔁 Перенести запись',
    #                                                                                    callback_data=f't;{date}')],
    #                                       [types.InlineKeyboardButton(text='⭕ Удалить запись', callback_data='deletebook')]])
    builder.button(text="⭕ Удалить запись", callback_data="deletebook")
    day, month_usr, week = (
        date.strftime("%d"),
        await translate_month(date.strftime("%B")),
        await weekday_translate(date.strftime("%A")),
    )
    await callback.message.answer(
        f"🗓️{day} {month_usr} {week}\n🕑{date.strftime('%H:%M')}\n{service}", reply_markup=builder.as_markup()
    )
    await state.update_data(books=f"{date};{service}")
    await state.set_state(UserStates.day_in_book)


@states_router.callback_query(F.data == "deletebook")
async def delete_book_func(message: types.CallbackQuery, state: FSMContext):
    day = await state.get_data()
    date = day["books"]
    date_send, service_name = date.split(";")[0], date.split(";")[1]
    date = datetime.strptime(date_send, "%Y-%m-%d %H:%M:%S")
    logger.debug(f"{date}\n{service_name}")
    # logger.info(f'Пользователь {message.from_user.username} в своей записи {day} {month} {time}')
    logger.info(f"Пользователь {message.from_user.username} хочет удалить бронь")
    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(text="✅ Да", callback_data=f"delconf_{message.from_user.id}"),
                types.InlineKeyboardButton(text="❌ Нет", callback_data="cancel"),
            ]
        ]
    )
    day, month_usr, week = (
        date.strftime("%d"),
        await translate_month(date.strftime("%B")),
        await weekday_translate(date.strftime("%A")),
    )
    await message.message.edit_text(
        f"Вы собираетесь удалить запись на {day} {month_usr} {week} в {date.strftime('%H:%M')} на {service_name}. "
        f"Подтвердить?",
        reply_markup=keyboard,
    )
    await state.set_state(UserStates.conf_del)
    json_obj = {"date": date_send, "service_name": service_name}
    await state.update_data(conf_del=json_obj)


@states_router.callback_query(F.data.startswith("delconf"), UserStates.conf_del)
async def delconf(message: types.CallbackQuery, state: FSMContext):
    await message.message.delete()
    data = await state.get_data()
    data = data["conf_del"]
    date, name_service = data.get("date"), data.get("service_name")
    date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    try:
        await delete_space(date, message.from_user.id, False)
        # await scheduler.remove_job()
        await record_canceletion(message)
        day, month_usr, week = (
            date.strftime("%d"),
            await translate_month(date.strftime("%B")),
            await weekday_translate(date.strftime("%A")),
        )
        await message.message.answer(
            f"Бронь на 🗓️{day} {month_usr}\n{week}\n🕑{date.strftime('%H:%M')} была успешно удалена"
        )
        sticker_status = await select_option(2)
        if sticker_status.status is True:
            await message.message.answer_sticker(
                "CAACAgQAAxkBAAEKmrBlOQxggvVokpYzSaCktEOptT71UQACdQADzjkIDRN4ogkrNlhsMAQ"
            )
    except AttributeError as e:
        logger.warning(
            f"Не получилось удалить запись пользователя id {message.from_user.id}! "
            f"Ошибка в delete_space или record_canceletion: {e}"
        )
    # TODO сделать перебор по дням. Чтобы вывзывать функцию нижу только когда нет свободных окон
    timestamp = await record_data_autobook(message.from_user.id, message.from_user.username, date, name_service)
    status_autobook = await select_option(1)
    logger.debug(f"status autobook {status_autobook.status}")
    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(text="✔️ Да", callback_data=f"autobook_{timestamp}"),
                types.InlineKeyboardButton(text="❌ Нет, спасибо", callback_data="cancel"),
            ]
        ]
    )
    logger.info(
        f"Пользователь {message.from_user.username} подтвердил удаление брони на {date.strftime('%d %B %H:%M')}..."
    )
    for admin in await admins_id():
        logger.info("sending messages about deleted book to admins")
        try:
            if message.from_user.username is None:
                user = await select_user(message.from_user.id)
                if status_autobook.status is True:
                    await bot.send_message(
                        admin,
                        f"Пользователь {message.from_user.full_name} {user.phone} успешно "
                        f"удалил бронь на <b>{date.strftime('%d %B %H:%M')}</b>. Сейчас начнется авторассылка",
                    )
                else:
                    await bot.send_message(
                        admin,
                        f"Пользователь @{message.from_user.full_name} {user.phone} успешно "
                        f"удалил бронь на <b>{date.strftime('%d %B %H:%M')}</b>. Авторассылка отключена",
                    )
            else:
                if status_autobook.status is True:
                    await bot.send_message(
                        admin,
                        f"Пользователь @{message.from_user.username} успешно удалил бронь на <b>{date.strftime('%d %B %H:%M')}"
                        f"</b>. Сейчас начнется авторассылка",
                    )
                else:
                    await bot.send_message(
                        admin,
                        f"Пользователь @{message.from_user.username} успешно удалил бронь на <b>{date.strftime('%d %B %H:%M')}"
                        f"</b>. Авторассылка отключена",
                    )
        except Exception as e:
            await bot.send_message(admin, f"Ошибка Exception as {e}")
    if status_autobook.status is True:  # авторассылка записи
        logger.debug(f"status autobook {status_autobook.status} INSIDE")
        users_awaiting = await select_users_from_awaiting_users()
        for user in users_awaiting:
            # if await check_active_books(user.id) is False:
            try:
                day, month_usr, week = (
                    date.strftime("%d"),
                    await translate_month(date.strftime("%B")),
                    await weekday_translate(date.strftime("%A")),
                )
                messages_props = await bot.send_message(
                    user.id,
                    f"{await greetings()}\n\nОсвободилось место\n\n<b>🗓️ {day} {month_usr}\n🕑 {date.strftime('%H:%M')}"
                    f"\n{week}</b>\n\nЖелаете записаться?\n\n"
                    f"<i>Данное сообщение сгенерировано автоматически</i>",
                    reply_markup=keyboard,
                )
                await record_user_id_message_id_to_autobook(timestamp, user.id, messages_props.message_id)
            except Exception as e:
                logger.info(
                    f"При рассылке автозаписи произошла ошибка при отправке пользователю {user.id} {user.username} {e}"
                )
                await delete_id_awaiting_users(user.id)
                # await bot.send_message(admin_id,
                #                        f'Что-то пошло не так во время рассылки пользователю @{user.username} {e}')
    await state.clear()


@states_router.message(UserStates.service_add)
async def service_add(message: types.Message, state: FSMContext):
    name_ser = str(message.text)
    await state.update_data(service_add=name_ser)
    await message.answer("Укажите <b>цену</b> услуги")
    await state.set_state(UserStates.service_add_price)


@states_router.message(UserStates.service_add_price)
async def service_add_price(message: types.Message, state: FSMContext):
    buttons = []
    # data = await state.get_data()
    # buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])
    buttons.append(
        [types.InlineKeyboardButton(text="Ограничения для данной услуги не нужны", callback_data="limitation_cancel")]
    )
    key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    if message.text and message.text.isdigit():
        await message.answer(
            "Введите процент, при достижении которого, запись на данную услугу будет недоступна", reply_markup=key
        )
        await state.update_data(service_add_price=message.text)
        await state.set_state(UserStates.service_add_proportion)
    else:
        await message.answer("Значение должно быть числом", reply_markup=key)


# Если ограничение не нужно оставить поле пустым


@states_router.message(UserStates.service_add_proportion)
async def service_add_proportion(message: types.Message, state: FSMContext):
    buttons, proportion = [], []
    buttons.append([types.InlineKeyboardButton(text="Отменить", callback_data="cancel")])
    key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    if message.text.isdigit():
        servicetypes = await select_servicetypes()
        for op in servicetypes:
            proportion.append(op.proportion)
        proportion.append(int(message.text))
        logger.debug(f"sum is {sum(proportion)}")
        if sum(proportion) > 100:
            await message.answer(
                f"Сумма пропорций услуг с учетом добавляемой составляет <b>{sum(proportion)}</b>\nВведите"
                f" значение до {100 - sum(proportion)} "
            )
            return
        data = await state.get_data()
        name_service, price_add = data["service_add"], data["service_add_price"]
        # price_add = data['price_add']
        await state.update_data(service_add_proportion=message.text)
        if await reg_service_type(name_service, price_add, message.text, True) is True:
            await message.answer("Услуга добавлена успешно!")
            await state.clear()
        else:
            await message.answer("Что-то пошло не так...")
        await state.clear()
    else:
        await message.answer("Значение должно быть числом", reply_markup=key)


@states_router.callback_query(F.data == "limitation_cancel")
async def cancel_limitations(message: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    # option_proportion = await select_option(6)
    name_service = data["service_add"]
    price_add = data["service_add_price"]
    # status = await change_proportion_status()
    await reg_service_type(name_service, price_add, 0, False)
    # name_service, price = data['service_add'], data['service_add_price']
    # await reg_service_type(name_service, price, '')
    await message.message.answer("Для услуги proportion_status установлен статус False. Услуга добавлена")
    await state.clear()


@states_router.callback_query(F.data.startswith("autobook_"))
async def autobook_start(message: types.CallbackQuery, state: FSMContext):
    # messages_id = await state.get_data()
    # redis_prop = storage.redis
    # data = redis_prop.get()
    buttons = []
    # messages_id = messages_id['messages_for_autobook']
    timestamp = int(message.data.split("_")[1])
    logger.debug(f"user_mes in autobook is {timestamp}")
    # await message.message.delete()

    records = await select_autobook_records()
    logger.debug(f"records {records}")
    # TODO: исправить автобук под новую базу
    for record in records:
        if int(record.timestamp) == int(timestamp):
            logger.debug(f"record_id {record.timestamp}")
            # data = await select_autobook_record(user_id)
            date, service_type = record.date, record.service_type
            # table = await get_table_for_delete(month_info)
            # month = await month_eng_to_rus(month_info)
            # times = await select_but(table, int(day))
            # position_time = times.admin_time.split(';').index(time)
            # logger.debug(f'times.client_id.split( {times.client_id.split(";")[position_time]}')
            # if times.client_id.split(';')[position_time] == ' ':
            servicetypes = await select_servicetypes()
            # day = message.data.split(';')[1]
            # month = message.data.split(';')[2]
            # time = message.data.split(';')[3]
            for service_type in servicetypes:
                buttons.append(
                    [
                        types.InlineKeyboardButton(
                            text=f"{service_type.name}", callback_data=f"cst_autobook_{service_type.name}"
                        )
                    ]
                )
            keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
            await bot.send_message(
                message.from_user.id, f"{await greetings()} \n\nВыберите услугу", reply_markup=keyboard
            )
            await state.set_state(UserStates.cst_autobook)
            date = datetime.strftime(date, "%Y-%m-%d %H:%M:%S")
            json_obj = {"date": date, "timestamp": timestamp}
            await state.update_data(cst_autobook=json_obj)
            return
            # await data_base_book_user(int(day), time, table, position_time, message)
    # else:
    await message.message.answer("К сожалению, место уже заняли")


@states_router.callback_query(F.data.startswith("cst_autobook"), UserStates.cst_autobook)
async def cst_autobook(message: types.CallbackQuery, state: FSMContext):
    # buttons = [[types.InlineKeyboardButton(text='📅 Добавить в календарь Android', callback_data='cal_android')],
    #            [types.InlineKeyboardButton(text='📅 Добавить в календарь iOS', callback_data='cal_ios')]]
    buttons = [[types.InlineKeyboardButton(text="📅 Добавить в календарь", callback_data="cal")]]
    key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    data = await state.get_data()
    # message.from_user.
    data_autobook = data["cst_autobook"]
    service_type = str(message.data).split("_")[2]
    logger.debug(f"service_types asmdkasdlkasmd {data_autobook}")
    service_data = await select_servicetypes()
    for props in service_data:
        if service_type == props.id:
            name_service = props.name
    date, timestamp = data_autobook.get("date"), data_autobook.get("timestamp")
    date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    # table = await get_table_for_delete(month_info)
    # status_proportion = await check_procent_of_service(table, name_service, message.from_user.id, message.from_user.username)
    # if status_proportion is True:
    #     return message.answer(f'К сожалению, мест на {name_service} не осталось :( Попробуйте выбрать другой тип услуги', show_alert=True)
    # elif status_proportion is False:
    #     await message.answer(f'Скорее всего, мастер не добавил окна. Сообщите ему об этом', show_alert=True)
    #     return
    records = await select_autobook_records()
    # logger.debug(f'records {records}')
    # logger.debug(
    #     f'date: {day}\ntable: {table}\nposition_time: {position_time}\nname_service: {name_service}\nmonth_name: {month}\n'
    #     f'time: {time}')
    # await data_base_book_user(int(day), table, int(position_time), message, name_service, month, time)
    info = await data_base_book_user(date, service_type, message)
    if info is not False:
        (
            date,
            service_type,
            add_event_name,
            add_event_username,
            event_uid_var,
            todo_uid_var,
            second_alarm_uid,
            daily_reminder_alarm_uid,
        ) = (
            info.get("date"),
            info.get("service_type"),
            info.get("add_event_name"),
            info.get("add_event_username"),
            info.get("event_uid_var"),
            info.get("todo_uid_var"),
            info.get("second_alarm_uid"),
            info.get("daily_reminder_alarm_uid"),
        )
        # logger.debug(
        #     f'status: {status}\nday: {day}\ntable: {table}\ntime: {time}\nservice_type: {service_type}\nadd_event_name: {add_event_name}\n'
        #     f'add_event_username: {add_event_username}\nevent_uid_var: {event_uid_var}\ntodo_uid_var: {todo_uid_var}\n'
        #     f'second_alarm_uid: {second_alarm_uid}\ndaily_reminder_alarm_uid: {daily_reminder_alarm_uid}')
        # try:
        event_ico, todo_ico = None, None
        try:
            event_ico, todo_ico = await add_event(
                user_id=message.from_user.id,
                date=date,
                service=service_type,
                name=add_event_name,
                username_user=add_event_username,
                uid_event=event_uid_var,
                uid_alarm_todo=todo_uid_var,
                uid_todo=todo_uid_var,
                # uid_second_alarm=second_alarm_uid,
                daily_reminder_alarm_uid=daily_reminder_alarm_uid,
            )
        except Exception as e:
            logger.error(f"Ошибка добавления записи в календарь: {e}")
        # logger.debug(f'status: {status}\nday: {day}\ntable: {table}\ntime: {time}\nservice_type: {service_type}\nadd_event_name: {add_event_name}\n'
        #       f'add_event_username: {add_event_username}\nevent_uid_var: {event_uid_var}\ntodo_uid_var: {todo_uid_var}\n'
        #       f'second_alarm_uid: {second_alarm_uid}\ndaily_reminder_alarm_uid: {daily_reminder_alarm_uid}')
        #     date = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
        #     date_for_user =
        day, month_usr, week = (
            date.strftime("%d"),
            await translate_month(date.strftime("%B")),
            await weekday_translate(date.strftime("%A")),
        )
        await message.message.answer(
            f"Спасибо!\nВы успешно записаны на \n\n<b>🗓️{day} {month_usr}\n🕑{date.strftime('%H:%M')}"
            f"\n{date.strftime('%A')}</b>\n\nДо встречи!",
            message_effect_id="5159385139981059251",
            reply_markup=key,
        )
        # await bot.set_message_reaction(message.from_user.id, mes_prop.message_id, [{"emoji": '❤'}])
        for record in records:
            if int(record.timestamp) == int(timestamp):
                logger.debug(f"record_id {record.timestamp}")
                for message_id, user_id in zip(record.message_id_send.split(";"), record.user_id_send.split(";")):
                    try:
                        await bot.delete_message(int(user_id), int(message_id))
                        logger.info(f"Успешно удалено сообщение авторассылки для юзера {user_id}.")
                    except Exception as e:
                        logger.info(
                            f"При удалении неактуальных сообщений во время autobook пользователя {user_id}. Ошибка {e}"
                        )
                await delete_data_autobook(record.timestamp)
        date_str = date.strftime("%d %B %H:%M")
        if await delete_id_awaiting_users(message.from_user.id) is True:
            logger.info(
                f"Пользователь {message.from_user.username} был удален из списка ожидания, так как "
                f"клиент согласился на предложение записаться на освободившееся окно на {date_str}"
                f"на {service_type}. Клиент записан"
            )
        for admin in await admins_id():
            user = await select_user(message.from_user.id)
            # try:
            day, month_usr, week = (
                date.strftime("%d"),
                await translate_month(date.strftime("%B")),
                await weekday_translate(date.strftime("%A")),
            )
            await bot.send_message(
                admin,
                f"Клиент @{message.from_user.username} "
                f"{message.from_user.full_name} {user.phone} записался на {day} {month_usr} {week} в {date.strftime('%H:%M')}"
                f" на {service_type} с помощью автозаписи",
            )
            # except Exception as e:
            #     logger.debug(f'Исключение в autobook_start states.py {e}')
        sticker_status = await select_option(2)
        if sticker_status.status is True:
            stickers = [
                "CAACAgQAAxkBAAEKg2JlKDPkFGk4XcPrn7tA4W3014EcAQACfQADzjkIDSgZQLclD7jiMAQ",
                "CAACAgQAAxkBAAEKg2RlKDQdUbju_maPBw6yIoB3TSeX1gACRgADzjkIDe9b4VwEnUr4MAQ",
                "CAACAgQAAxkBAAEKhrplKt0owgryJsECn-8f0HeOJNIqPgACsgADzjkIDfFwEFWqXzndMAQ",
                "CAACAgQAAxkBAAEKhrxlKt08M6nHCnHYvB_KE2i-OQFbeQACNwADzjkIDYkSRQa-lhE4MAQ",
                "CAACAgQAAxkBAAEKhr5lKt3GdUI0ciEVKsza5JusVf9UAANYAAPOOQgNGExgGzL1CNMwBA",
            ]
            sticker = random.randint(0, len(stickers) - 1)
            stickers_prop = await select_option(2)
            if stickers_prop.status is True:
                await bot.send_sticker(message.from_user.id, stickers[sticker])
            # return
        await state.clear()
        await state.set_state(UserStates.add_calendar_device)
        await state.update_data(add_calendar_device=f"{event_ico};{todo_ico}")
    else:
        await message.message.answer("К сожалению, место уже заняли")
        await state.clear()


@dp.callback_query(F.data == "cal", UserStates.add_calendar_device)
async def change_opt_choose(message: types.CallbackQuery, state: FSMContext):
    get_data = await state.get_data()
    event_and_todo_ico = get_data["add_calendar_device"]
    event_ico, todo_ico = event_and_todo_ico.split(";")[0], event_and_todo_ico.split(";")[1]
    # flag = False
    # for admin in config.admins_id:
    #     if message.from_user.id == admin:
    #         flag = True
    # if flag is False:
    #     event_ico = event_ico.replace("admin_", "", 1)  # Заменяет только первый вхождение
    print("event_ico", event_ico)
    logger.debug(f"event_ico {event_ico}")
    path = await get_path_to_ics_files()
    event_ico = FSInputFile(Path(path, event_ico))
    todo_ico = FSInputFile(Path(path, todo_ico))
    await message.message.answer_document(event_ico, caption="Событие в календарь")
    await message.message.answer_document(todo_ico, caption="Задача для списка TODO")
    # if device == 'android':
    #     logger.info(f'Пользователь id{message.from_user.id} @{message.from_user.username} {message.from_user.full_name}'
    #                  f' выбрал android календарь')
    #     event_ico = FSInputFile(Path('ico_files', event_ico))
    #     todo_ico = FSInputFile(Path('ico_files', todo_ico))
    #
    #     # await message.message.a
    # elif device == 'ios':
    #     logger.info(
    #         f'Пользователь id{message.from_user.id} @{message.from_user.username} {message.from_user.full_name}'
    #         f' выбрал iOS календарь')
    #     # caldav_text_anounce = ('Всем привет 👋🏼 \n\n'
    #     #                        'Теперь появилась возможность синхронизировать ваши записи на процедуру с календарем!\n\n'
    #     #                        'Эта функция в боте будет добавлять их в ваш календарь на айфоне, удалять, если ваши '
    #     #                        'планы поменялись и изменять данные о записи, если это требуется. Более того, напомнить '
    #     #                        'о записи смогут и связанные с айфоном устройства (airpods, carplay, homepod, watch, '
    #     #                        'устройства умного дома и тд). А для любителей планировать свой день через листы TODO, '
    #     #                        'бот создаст задачу о посещении процедуры и отправит вашему айфону.\n\nЭто может быть '
    #     #                        'очень удобно, поможет не забыть и не пропустить свою запись, даже если нет доступа к '
    #     #                        'интернету или в телеграм боте будут сбои.')
    #     with open(Path('users_uncrypted'), 'r', encoding='utf-8') as f:
    #         lines = f.readlines()
    #         for line in lines:
    #             if int(line.split(':')[0]) == message.from_user.id:
    #                 video_instruction = FSInputFile(Path('IMG_6255.MP4'))
    #                 await message.message.answer_video(video_instruction, caption=f'{caldav_text_anounce}\n\n'
    #                                              f'Для подключения: Настройки -> Календарь -> Учетные записи -> '
    #                                              f'Добавить учетную запись -> Другое -> Учетная запись CalDAV\n'
    #                                              f'Сервер: calendar.example.com\n'
    #                                              f'Пользователь: <b>{line.split(":")[0]}</b>\nПароль: <b>{line.split(":")[1]}</b>\n')
    #                 # await message.message.answer_video(video_instruction, caption='Инструкция как подключите календа')


@states_router.callback_query(F.data.startswith("change;"), UserStates.admin_options)
async def change_opt_choose(message: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    mes_id = data["admin_options"]
    buttons = []
    option, status, opt_id = message.data.split(";")[1], message.data.split(";")[2], message.data.split(";")[3]
    logger.info(f"Статус {option} изменен")
    await change_opt_status(int(opt_id))
    options = await select_options()
    for option in options:
        # buttons.append(f'{option.name}: {option.status}')
        if option.status is False:
            marker = "❌"
            await send_telegram(f"Admin {message.from_user.id} снял блокировку на следующий месяц на {marker}")
        else:
            marker = "✔️"
            await send_telegram(f"Admin {message.from_user.id} включил блокировку на следующий месяц на {marker}")
        logger.debug(f"change;{option.name};{marker};{option.id}")
        buttons.append(
            [
                types.InlineKeyboardButton(
                    text=f"{option.name_rus}: {marker}", callback_data=f"change;{option.name};{marker};{option.id}"
                )
            ]
        )
    buttons.append([types.InlineKeyboardButton(text="Отменить", callback_data="cancel")])
    key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    # await send_telegram(f'Admin {message.from_user.id} изменил статус блокировки на следующий месяц на {marker}')
    await bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=mes_id, reply_markup=key)


@states_router.callback_query(F.data.startswith("changeoption_"))
async def change_opt_change(message: types.CallbackQuery):
    target_option, status = message.data.split("_")[1], message.data.split("_")[2]
    if status is False:
        status = True
    else:
        status = False
    if await change_opt_status(target_option) is True:
        await message.message.answer(f"Статус опции {target_option} изменен на {status}")


@states_router.callback_query(UserStates.month_admin_del)
async def delete_space_state(message: types.CallbackQuery, state: FSMContext):
    await message.message.delete()
    buttons = []
    await state.update_data(month_admin_del=message.data)
    # data = state.get_data()
    # data = data
    # logger.debug(f'message.data {message.data}')
    table = await get_table_for_delete(message.data)
    days = await select_days_db(table)
    for day in days:
        buttons.append([types.InlineKeyboardButton(text=day, callback_data=day)])
    buttons.append([types.InlineKeyboardButton(text="Отменить", callback_data="cancel")])
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.message.answer("Выбери дату", reply_markup=keyboard)
    await state.set_state(UserStates.day_admin_del)
    # table = await get_table_for_delete(data)


@states_router.callback_query(UserStates.time_admin_del)
async def time_del(message: types.CallbackQuery, state: FSMContext):
    await state.update_data(time_admin_del=message.data)
    data = await state.get_data()
    month_admin_del = data["month_admin_del"]
    day_admin_del = data["day_admin_del"]
    logger.debug(f"day_admin_del {day_admin_del}")
    await commit_delete_windows_admin(month_admin_del, day_admin_del, message)
    await message.message.delete()
    await message.message.answer(f"Окно на {day_admin_del} {month_admin_del} {message.data} успешно удалено!")
    logger.info(
        f"Место на {day_admin_del} {month_admin_del} {message.data} удалено админом {message.from_user.username}"
    )
    logger.debug("Окно успешно удалено")


@states_router.callback_query(UserStates.blacklist)
async def blacklist_cq(message: types.CallbackQuery, state: FSMContext):
    # await state.clear()
    builder, i = InlineKeyboardBuilder(), 0
    banned_users = []
    buttons, i, n, a, count, usernames, names, phones = [], 0, 1, 0, [], [], [], []
    if message.data == "add_bl" or message.data == "del_bl":
        users = await select_users()
        for user in users:
            list_changer.update_count(user.id)
            list_changer.update_usernames(user.username)
            list_changer.update_names(user.name)
            list_changer.update_phones(user.phone)
        for user in users:
            logger.debug(f"IiI {i}")
            builder.button(
                text=f"{user.id} {user.username} {user.name} 📞 {user.phone}",
                callback_data=Blacklist_record(user_id=user.id, action=message.data).pack(),
            )
            if i == 80:
                break
            i += 1
        builder.adjust(1)
        builder.row(
            types.InlineKeyboardButton(text="⬅️", callback_data="blacklistaction_back"),
            types.InlineKeyboardButton(text="➡️", callback_data="blacklistaction_next"),
        )
        builder.row(types.InlineKeyboardButton(text="Отменить", callback_data="cancel"))
        logger.debug(f"i after cycle {i}")
        # builder.button
        # buttons.append([types.InlineKeyboardButton(text='')])
        # key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
        id_message = await bot.send_message(
            message.from_user.id, "Выберите пользователя", reply_markup=builder.as_markup()
        )
        # await state.update_data(blacklist=)
        # await state.set_state(UserStates.blacklist_add_aa)
        await state.set_state(Admin_record_manual.change_list_blacklist)
        await state.update_data(change_list_blacklist=f"{i};{id_message.message_id}")
    # elif message.data == 'del_bl':
    #     await message.message.answer('Введите username (без @)  пользователя, которого нужно удалить из черного списка')
    elif message.data == "list_bl":
        users = await select_users()
        for user in users:
            if user.blacklist_status == True:
                banned_users.append(f"{user.username} phone: {user.phone}\n")
        await message.message.answer(f"Черный список:\n\n{banned_users}")
        logger.info("Вывод черного списка")
        await state.clear()
        return
    # await state.set_state(UserStates.blacklist_add_aa)


@states_router.callback_query(F.data.startswith("blacklistaction"), Admin_record_manual.change_list_blacklist)
async def blacklistaction_changer(message: types.CallbackQuery, state: FSMContext):
    builder, n = InlineKeyboardBuilder(), 1
    action_type = message.data.split("_")[1]
    data = await state.get_data()
    # logger.debug(f'get_quantity_rows_users {await get_quantity_rows_users()}')
    list_var = str(data["change_list_blacklist"])
    # count, usernames, names, phones = list(count.split(';')[0]), list(count.split(';')[1]), list(count.split(';')[2]), list(count.split(';')[3])
    list_var, id_message = int(list_var.split(";")[0]), list_var.split(";")[1]
    # logger.debug(f'count {count}')
    count, usernames, names, phones = list_changer.get_all_list_changer()
    logger.debug(f"count {count} \nusernames {usernames},\nnames {names},\nphones {phones}")
    users = await select_users()
    if action_type == "next":
        logger.debug(f"list {list_var}")
        quantity_iteration = int(list_var)
        # list += 90
        logger.debug(f"range {range(list_var, len(users))}\ncount {count}")
        count_len = len(count)
        for i, user_id, username, name, phone in zip(range(count_len), count, usernames, names, phones):
            logger.debug(f"I {i}")
            try:
                logger.debug(f"{list_var} <= {int(i)} <= {list_var + 87}")
                # if list >= int(i) <= list+87:
                if list_var <= int(i) <= list_var + 87:
                    logger.debug(f"iii {quantity_iteration}\nuser_id {user_id}\nusername {username}\nname {name}")
                    builder.button(
                        text=f"{user_id} {username} {name} 📞 {phone}",
                        callback_data=Blacklist_record(user_id=int(user_id), action=action_type).pack(),
                    )
                    if quantity_iteration == int(list_var) + 90:  # 90 - максимум инлайн кнопок от телеги
                        list_var = quantity_iteration
                        break
                    quantity_iteration += 1
                # count += 1
            except KeyError as e:
                logger.debug(f'Исключение при кнопке "вперед" {e}')
        list_var += 87
    elif action_type == "back":
        logger.debug(f"list {list_var}")
        quantity_iteration = int(list_var)
        # list += 90
        logger.debug(f"range {range(list_var, len(users))}\ncount {count}")
        # for user in users:
        list_var -= 87
        count_len = len(count)
        for i, user_id, username, name, phone in zip(range(count_len), count, usernames, names, phones):
            logger.debug(f"I {i}")
            # if quantity_iteration >= int(i) >= quantity_iteration-87:
            logger.debug(f"{list_var - 87} <= {int(i)} <= {list_var}")
            if list_var - 87 <= int(i) <= list_var:
                logger.debug(f"iii {quantity_iteration}")
                builder.button(
                    text=f"{user_id} {username} {name} 📞 {phone}",
                    callback_data=Blacklist_record(user_id=user_id, action=action_type).pack(),
                )
                quantity_iteration -= 1
        # list -= 87
    builder.adjust(1)
    builder.row(
        types.InlineKeyboardButton(text="⬅️", callback_data="blacklistaction_back"),
        types.InlineKeyboardButton(text="➡️", callback_data="blacklistaction_next"),
    )
    builder.button(text="Отменить", callback_data="cancel")
    id_message = await message.message.edit_reply_markup(inline_message_id=id_message, reply_markup=builder.as_markup())
    await state.update_data(change_list_blacklist=f"{list_var};{id_message.message_id};{count}")


@states_router.callback_query(Blacklist_record.filter())
async def blacklist_addd(message: types.CallbackQuery, callback_data: Blacklist_record):
    logger.info(f"blacklist is ready {message.data}")
    builder = InlineKeyboardBuilder()
    # id_user = int(message.data.split('_')[1])
    # id_user = int(message.data.split('_')[1])
    user_props = await select_user(callback_data.user_id)
    if callback_data.action == "add_bl":
        builder.button(text="Да", callback_data=f"confbl_add_{callback_data.user_id}")
        builder.button(text="Отменить", callback_data="cancel")
        await message.message.answer(
            f"Добавить пользователя @{user_props.username} {user_props.phone} в черный список?",
            reply_markup=builder.as_markup(),
        )
    elif callback_data.action == "del_bl":
        builder.button(text="Да", callback_data=f"confbl_del_{callback_data.user_id}")
        builder.button(text="Отменить", callback_data="cancel")
        await message.message.answer(
            f"Удалить пользователя @{user_props.username} {user_props.phone} из черного списка?",
            reply_markup=builder.as_markup(),
        )


@states_router.callback_query(F.data.startswith("confbl"))
async def block_confirm_yes(message: types.CallbackQuery, state: FSMContext):
    parts = message.data.split("_")
    action, user_id = parts[1], parts[2]
    logger.info(
        f'Действие "{action}" с пользователем {user_id} в черном списке подтверждено от админа {message.from_user.username}'
    )
    if action == "del":
        ok = await out_from_blacklist(user_id)
        await message.answer("Пользователь разблокирован" if ok else "Что-то пошло не так", show_alert=True)
    else:
        ok = await add_to_blacklist(user_id)
        await message.answer("Пользователь заблокирован" if ok else "Что-то пошло не так", show_alert=True)


@typying.message(UserStates.mail, flags={"long_operation": "typing"})
async def mail_on(message: types.Message, state: FSMContext):
    logger.info(f"Поехала рассылка {message.html_text}")
    await state.clear()  # завершаем состояние принудительно
    users = await select_users()
    for admin in await admins_id():
        logger.debug(f"admin axcczx admin {admin}")
        if admin == message.from_user.id:
            for user in users:  # берем список со всеми юзерами
                try:  # начиаем обрабатывать ошибки
                    if user.id == message.from_user.id:
                        props_messsage = await bot.forward_message(user.id, message.from_user.id, message.message_id)
                    else:
                        props_messsage = await bot.forward_message(user.id, message.from_user.id, message.message_id)
                    await record_message_nameid(props_messsage.text, props_messsage.message_id)
                    # await asyncio.sleep(0.33)  # делаем ожидание 0.33 сек, чтобы не произошел конфликт с серверами Telegram
                except Exception as e:
                    logger.info(f"Раасылка не удалась. Исключение {e}. User {user.id}")
                    await set_block_status_user(user.id)
    logger.info(f"Рассылка с сообщением\n{message.html_text}\nзавершена!")
    return
    # elif message.from_user.id == config.admins_id[0]:
    #     logger.debug(f'mes id {message.from_user.id}')
    #     for user in users:  # берем список со всеми юзерами
    #         try:  # начиаем обрабатывать ошибки
    #             await bot.forward_message(user.id, message.from_user.id, message.message_id)
    #             await sleep(0.33)  # делаем ожидание 0.33 сек, чтобы не произошел конфликт с серверами Telegram
    #         except Exception as e:
    #             logger.info(f'Раасылка не удалась. Исключение {e}. User {user.id}')
    #             for admin in config.admins_id:
    #                 await bot.send_message(admin, f'Рассылка пользователю @{user.username} не удалась {e}')
    #             pass
    #     logger.info(f'Рассылка с сообщением\n{message.html_text}\nзавершена!')


@states_router.callback_query(F.data == "route")
async def send_route(message: types.CallbackQuery):
    logger.info(f"Запрос на маршрут от {message.from_user.username} {message.from_user.full_name}")
    location = await get_location_db()
    latitude, longitude = float(str(location.options).split(", ")[0]), float(str(location.options).split(" ")[1])
    latitude, longitude = float("55.839553"), float("38.203119")
    await message.message.answer("Нажмите на геолокацию и выберите приложение в котором хотите построить маршрут📍")
    await message.message.answer_location(latitude, longitude)


# @states_router.ca

# @states_router.errors()
# async def errors_handlers(message: types.ErrorEvent):
#     info_error = await message
#     logger.warning(f'info about error:\n{info_error}')


@typying.callback_query(F.data == "get_advice", flags={"long_operation": "typing"})
async def getting_advice(message: types.CallbackQuery):
    if not config.ENABLE_AI:
        return await message.answer("Функция ИИ сейчас отключена.", show_alert=True)
    logger.info(f'Выбран "получить совет" от пользователя id {message.from_user.id} {message.from_user.username}')
    async with aiohttp.ClientSession() as session:
        proxy_auth = aiohttp.BasicAuth(os.getenv("USER_PROXY"), os.getenv("PASSWORD_PROXY"))
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {
                    "role": "user",
                    "content": "Представь, что ты мастер по маникюру. Дай совет по уходу за ногтями после после маникюра",
                }
            ],
        }
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {str(os.getenv('OPENAI_API_KEY'))}"}
        # json_body = await
        async with session.post(
            "https://api.openai.com/v1/chat/completions",
            proxy=os.getenv("OPENAI_PROXY_URL") or None,
            json=data,
            proxy_auth=proxy_auth,
            headers=headers,
        ) as resp:
            # logger.debug(await resp.text())
            datas = await resp.json()
            total = datas.get("choices")[0].get("message").get("content")
            resp = total.encode("utf-8").decode()
            logger.debug(f"total {resp}")
            return await message.message.answer(f"{resp}")
    # await message.answer('')


@dp.message(F.web_app_data)
async def handle_web_app_data(message: types.Message):
    # Данные, полученные из мини-приложения
    data = message.web_app_data.data

    # Создаём инлайн-кнопку с callback_data
    markup = InlineKeyboardBuilder()
    markup.add(InlineKeyboardButton(text="Перейти", url="https://t.me/rootvpnbot?start=govpn"))

    await message.answer(f"Данные получены: {data}", reply_markup=markup.as_markup())


# @dp.callback_query(F.data == 'govpn')
# async def govpn_func(message: types.CallbackQuery):


@dp.message.middleware()
async def try_to_record(
    handler: typing.Callable[[types.Message, dict[str, Any]], Awaitable[Any]],
    event: types.Message,
    data: dict[str, Any],
):
    # await select_user(upd.message.from_user.id)
    user_target = await select_user(event.from_user.id)
    if user_target != None:
        await update_user(event)
    else:
        try:
            logger.debug(f"user_target.blacklist_status {user_target.blacklist_status}")
            if user_target.blacklist_status is True:
                await bot.send_message(
                    event.from_user.id,
                    "К сожалению, бот для вас недоступен. Свяжитесь, пожалуйста, с администратором, мастером",
                )
                for admin in await admins_id():
                    await bot.send_message(
                        admin,
                        f"Пользователь @{event.from_user.username} {event.from_user.full_name} тел. {user.phone}"
                        f" сделал запрос, но получил отказ в обслуживании",
                    )
                logger.info("Запрос от юзера из Черного списка")
                return
        except Exception as e:
            logger.debug(f"новый пользователь {event.from_user.username} {e}")
        return await handler(event, data)
    # user_check = await select_user(event.from_user.id)
    # if user_check.phone == '':
    #     logger.info(
    #         f'Пользователь id {event.from_user.id} {event.from_user.full_name} без юзернейма. Прошу номер телефона...')
    #     builder = ReplyKeyboardBuilder()
    #     builder.row(types.KeyboardButton(text="Поделиться номером телефона", request_contact=True))
    #     await event.answer(
    #         'Ой! \n\nНеобходимо поделиться номером телефона. Это нужно для интеграции с другими сервисами. Пожалуйста, нажмите на '
    #         '"Поделиться номером телефона", которая расположена ниже', one_time_keyboard=True,
    #         reply_markup=builder.as_markup(resize_keyboard=True),
    #         input_field_placeholder='Нужен номер телефона')
    #     # await state.set_state(UserStates.phone_number)
    #     return
    return await handler(event, data)
    # await asyncio.sleep(3.0)
    logger.debug("client recorded")
    # logger.debug(f'event_type {event}')
    logger.debug("готово")
    # user_target = await select_user(event.from_user.id)
    logger.debug(f"event {event}\ndata {data}")
    return await handler(event, data)


@dp.errors()
async def some_error(event: types.ErrorEvent):
    logger.critical("Critical error caused by %s", event.exception, exc_info=True)
    logger.debug(f"event_type {event.update.event_type}")
    # for admin in config.admins_id:
    if event.update.event_type == "callback_query":
        await bot.send_message(
            chat_id=int(os.getenv("ADMIN_CHAT_ID", "0")),
            text=f"error from user action {event.update.callback_query.from_user.id} <b>{event.exception}</b>",
        )
    elif event.update.event_type == "message":
        await bot.send_message(
            chat_id=int(os.getenv("ADMIN_CHAT_ID", "0")),
            text=f"error from user action {event.update.message.from_user.id} <b>{event.exception}</b>",
        )
    if event.update.event_type == "callback_query" or event.update.event_type == "Message":
        stickers_prop = await select_option(2)
        if stickers_prop.status is True:
            await bot.send_sticker(
                event.update.callback_query.from_user.id,
                sticker="CAACAgEAAxkBAAEK_MRlgEoPe3Lo1_FyBCm5rGqD8nG4lAACswAD9u8uLa1KGyuY6_-uMwQ",
            )
        await bot.send_message(
            event.update.callback_query.from_user.id,
            "У-у-упс! Внутри бота что-то пошло не так.😬😬😬 Пожалуйста, сообщите об этом мастеру",
        )

    # event.update.message.from_user.id


# @dp.callback_query.outer_middleware()
# async def try_record_inline(
# handler: typing.Callable[[types.CallbackQuery, Dict[str, Any]], Awaitable[Any]],
# event: types.CallbackQuery,
# data: Dict[str, Any]):
#     logger.debug('checked')


@typying.callback_query(F.data == "picture", flags={"long_operation": "upload_photo"})
async def state_picture(message: types.CallbackQuery):
    types_manicuer = {
        1: "Классический маникюр",
        2: "Френч маникюр",
        3: "Градиентный маникюр",
        4: "Втирка маникюр",
        5: "Маникюр с дизайном",
        6: "Гель-лаковый маникюр",
        7: "Фолдинг маникюр",
        8: "Японский маникюр",
    }
    prompt = types_manicuer.get(random.randint(1, 8))
    # img_prompt = message.text.split(';')[1]
    async with aiohttp.ClientSession() as session:
        proxy_auth = aiohttp.BasicAuth(os.getenv("USER_PROXY"), os.getenv("PASSWORD_PROXY"))
        data = {"model": "dall-e-3", "prompt": prompt, "n": 1, "size": "1024x1024"}
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {str(os.getenv('OPENAI_API_KEY'))}"}
        # json_body = await
        async with session.post(
            "https://api.openai.com/v1/images/generations",
            proxy=os.getenv("OPENAI_PROXY_URL") or None,
            json=data,
            proxy_auth=proxy_auth,
            headers=headers,
        ) as resp:
            logger.debug(await resp.text())
            datas = await resp.json()
            logger.info(
                f"Запрос на 'дизайн от нейросети' от id {message.from_user.id} @{message.from_user.username}."
                f"\nСодержание ответа: {datas}"
            )
            # cargo_for_iteration = datas.get('data')
            try:
                check_error = datas.get("error")
                await message.message.answer(
                    f"При выполнении запроса произошла ошибка {check_error}. "
                    f'Запроcите "дизайн ногтей" еще раз, пожалуйста'
                )
                logger.info(
                    f"Получена ошибка при выполнении запроса к dalle 3 от юзера id {message.from_user.id} Ошибка {e}"
                )
                return
            except Exception as e:
                logger.debug(f"Ошибок при запросе к dall-e нет {e}")
            total = datas.get("data")[0].get("url")
            # resp = total.encode('utf-8').decode()
            logger.debug(f"total {resp}")
            # return await message.answer(f'{total}')
    # get_caption = datas.get('data')[0].get('revised_prompt')
    media_group = MediaGroupBuilder(caption=prompt)
    media_group.add_photo(media=total)
    await bot.send_media_group(message.from_user.id, media=media_group.build())


# @typying.callback_query(F.data == 'get_advice', flags={'long_operation': 'typing'})
# @typying.message(F.text == 'тест', flags={'long_operation': 'typing'})
# async def fake_ai_answer(message: types.Message):
#     await asyncio.sleep(3)
#     mes = ('Привет! Поздравляю с новым маникюром! Тебе точно идут эти ногти, они выглядят красиво!\n\n'
#            'Чтобы сохранить маникюр в отличном состоянии и иметь здоровые ногти, вот несколько советов по уходу:\n\n'
#            '1. Регулярно увлажняй кожу рук и ногтевую пластину, использование специальных кремов или масел поможет предотвратить сухость и ломкость ногтей.\n'
#            '2. Не забывай о защите ногтей от воздействия агрессивных внешних факторов, таких, как контакт с химическими веществами, чрезмерное воздействие воды или травмирование ногтей.\n'
#            '3. Если у тебя натуральные ногти, избегай чрезмерного обрезания, лучше подпили их файлом. Это поможет предотвратить их слом и ослабление.\n'
#            '4. Если у тебя искусственные ногти, старайся не использовать их в качестве инструмента для открывания упаковок и т.д. Соблюдай осторожность, чтобы избежать их повреждения\n\n'
#            'Желаю тебе прекрасного дня с новым маникюром! Будь уверен(а) в себе и наслаждайся своими красивыми ногтями!')
#     await message.answer(mes)


@typying.callback_query(F.data == "get_advice_1")
async def getting_advice(message: types.CallbackQuery):
    async with aiohttp.ClientSession() as session:
        mes = "чат представь, что ты мастер по маникюру. Поздравь пользователя с новым маникюром, дай ему советы по уходу и пожелай ему хорошего дня"
        proxy_auth = aiohttp.BasicAuth(str(os.getenv("USER_PROXY")), os.getenv("PASSWORD_PROXY"))
        data = {"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": mes}]}
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {str(os.getenv('OPENAI_API_KEY'))}"}
        # json_body = await
        async with session.post(
            "https://api.openai.com/v1/chat/completions",
            proxy=os.getenv("OPENAI_PROXY_URL") or None,
            json=data,
            proxy_auth=proxy_auth,
            headers=headers,
        ) as resp:
            logger.debug(await resp.text())
            datas = await resp.json()
            total = datas.get("choices")[0].get("message").get("content")
            resp = total.encode("utf-8").decode()
            logger.debug(f"total {resp}")
            return await message.answer(f"{resp}")


@states_router.message()
async def unknown_text_handler(message: types.Message):
    logger.info(
        f"Неизвестный текст от id {message.from_user.id} {message.from_user.username}: "
        f"{message.text} | {message.forward_sender_name}"
    )
    builder = InlineKeyboardBuilder()
    for admin in await admins_id():
        if message.from_user.id == admin and message.forward_from:
            logger.debug(f"reply user id {message.forward_from.id}")
            user_get = await select_user(message.from_user.id)
            builder.button(text="✍🏻 Записать", callback_data=f"adm_conf;record;{message.forward_from.id}")
            builder.button(text="📕 Записи", callback_data=f"adm_conf;watch;{message.forward_from.id}")
            if user_get.blacklist_status is True:
                builder.button(text="🔓 Разблокировать", callback_data=f"user_unlock_{message.forward_from.id}")
            else:
                builder.button(text="🔒 Заблокировать", callback_data=f"user_lock_{message.forward_from.id}")
            builder.adjust(1)
            await message.answer(
                f"Выберите действие для @{message.forward_from.username} {message.forward_from.full_name} {user_get.phone}",
                reply_markup=builder.as_markup(),
            )
            if await select_user(message.forward_from.id) is None:
                await register_client_by_admin(
                    message.forward_from.id, message.forward_from.username, message.forward_from.full_name
                )
            return
        elif message.from_user.id == admin and message.forward_origin.type == "hidden_user":
            await message.answer(
                "К сожалению, пользователь запретил ссылаться на его сообщения.\nДля взаимодействия с ним, "
                "добавьте его в контакты телефона и отправьте сюда его контакт"
            )
            return
    kb_users = [
        [types.KeyboardButton(text="✍🏻Записаться")],
        [types.KeyboardButton(text="📕Мои записи")],
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb_users, resize_keyboard=True)
    for admin in await admins_id():
        await bot.send_message(admin, f"Неизвестный текст от id {message.from_user.id} @{message.from_user.username}")
    await message.answer(
        "Я вас вообще не понимаю. Воспользуйтесь командами из меню или кнопками ниже. Если нужна помощь "
        "нажмите /heeeeeelp",
        input_field_placeholder="Ну, ты че?",
        reply_markup=keyboard,
    )


# await dp.feed_update(bot, update=)
