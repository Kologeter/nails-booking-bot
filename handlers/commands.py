import json
import random
import typing
from datetime import datetime

from aiogram import F, Router, types
from aiogram.filters import CommandObject, CommandStart
from aiogram.filters.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from data.config import admins_id
from handlers.chanel import send_telegram
from handlers.filters import Cst
from handlers.monts_dicts import translate_month, weekday_translate
from handlers.schedulers.tech_func import greetings

# from handlers.monts_dicts import fromdigit_to_months, next_month, translate_month, month_rus_to_eng_digit, \
#     weekday_translate, get_num_rus_month, month_get_digit, buts_list, month_rus_to_eng, current_month, month_eng_to_rus
from loader import bot, dp, logger
from utils.caldav_func import add_event
from utils.db_api.db_quick_commands import (
    add_awaiting,
    data_base_book_user,
    delete_users_from_awaiting,
    record_partner_user_table,
    record_phone,
    register_client,
    select_book_user,
    select_free_spaces,
    select_option,
    select_partner,
    select_prop,
    select_servicetypes,
    select_user,
)

# # locale.setlocale(
# #     category=locale.LC_ALL,
# #     locale="Russian"  # Note: do not use "de_DE" as it doesn't work
# )

text_commands = Router()


class UserStates(StatesGroup):
    idea_to_ai, change_portfolio, manual_add_calendar_device = State(), State(), State()
    optional_book, optional_book1, service_add, service_add_price = State(), State(), State(), State()
    service_type_choose, time_to_back, state_for_transfer = State(), State(), State()
    conf_del, choosing_month_with_service, choosing_month_duble = State(), State(), State()
    continue_or_clen, transfer_mes, transfer_cargo = State(), State(), State()
    continue_or_clen_delete, messages_for_autobook = State(), State()
    choosing_month_json, service_add_proportion, mode_ai = State(), State(), State()
    continue_or_clen_stay, service_additionally = State(), State()
    admin_options, add_calendar_device, change_price = State(), State(), State()
    transfer, cst_autobook, photo_to_ai, transfer_photo_to_ai = State(), State(), State(), State()
    time_two = State()
    date_two = State()
    date = State()
    time = State()
    but_quantity = State()
    but = State()
    day = State()
    phone_number = State()
    month_admin_del = State()
    day_admin_del = State()
    time_admin_del = State()
    but_quantity_two = State()
    but_two = State()
    day_two = State()
    books = State()
    day_in_book = State()
    mail = State()
    blacklist = State()
    blacklist_add = State()
    choosing_month = State()
    blacklist_add_aa = State()


async def keyboard_for_click(date):
    """
    Клавиатура для подтверждения записи

    :param date: дата строка в формате '%d %B %H:%M' для кнопки назад

    """
    #
    # if next_month == True:
    #     butt = [[types.InlineKeyboardButton(text='Подтвердить', callback_data='confirm_two'),
    #              types.InlineKeyboardButton(text='Отменить', callback_data='cancel')]]
    #     key = types.InlineKeyboardMarkup(inline_keyboard=butt)
    # elif next_month == False:
    # elif next_month == False:
    date = datetime.strftime(date, "%Y %d %B %A")
    butt = [
        [types.InlineKeyboardButton(text="✅Подтвердить", callback_data="confirm")],
        [
            types.InlineKeyboardButton(text="⬅️ Назад", callback_data=f"m_c;{date};back"),
            types.InlineKeyboardButton(text="Отменить", callback_data="cancel"),
        ],
    ]
    key = types.InlineKeyboardMarkup(inline_keyboard=butt)
    return key


@text_commands.message.middleware()
async def middleware_mes_admin_filter(
    handler: typing.Callable[[types.Message, dict[str, typing.Any]], typing.Awaitable[typing.Any]],
    event: types.Message,
    data: dict[str, typing.Any],
):
    if event.contact:
        if event.contact.user_id == event.from_user.id:
            logger.info(f"Предоставлен номер телефона от id {event.from_user.id}")
            await record_phone(event)
    user_check = await select_user(event.from_user.id)
    # if event.from_user.username is None and user_check.phone == '':
    # if user_check
    if user_check is not None and user_check.phone == "":
        logger.info(
            f"Пользователь id {event.from_user.id} {event.from_user.full_name} без юзернейма. Прошу номер телефона..."
        )
        builder = ReplyKeyboardBuilder()
        builder.row(types.KeyboardButton(text="Подтвердить номер телефона", request_contact=True))
        await event.answer(
            "Для того чтобы, чтобы иметь возможность связаться с Вами и пользоваться всеми возможностями бота, необходимо подтвердить номер телефона, нажав на кнопку "
            '"Подтвердить номер телефона"',
            one_time_keyboard=True,
            reply_markup=builder.as_markup(resize_keyboard=True),
            input_field_placeholder="Нужен номер телефона",
        )
        # await state.set_state(UserStates.phone_number)
        return
    return await handler(event, data)


# @dp.message(Command('deletespaces'))
# async def deletespaces(message: types.Message, state: FSMContext):


@dp.callback_query(F.data == "confirm")
async def confirm(message: types.CallbackQuery, state: FSMContext):
    from loader import storage

    buttons = [[types.InlineKeyboardButton(text="📅 Добавить в календарь", callback_data="cal")]]
    key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.message.delete()
    wait_message = await message.message.answer("Пожалуйста, подождите...")
    redis_prop = storage.redis
    data = await redis_prop.get(f"user_id:{message.from_user.id}")
    if not data:
        await bot.delete_message(chat_id=message.from_user.id, message_id=wait_message.message_id)
        await message.message.answer(
            "Сессия записи устарела. Пожалуйста, начните запись заново, нажав «✍🏻Записаться»."
        )
        return
    data = json.loads(data)
    name_service, price, manual, message_id, date = (
        data.get("name_service"),
        data.get("price_service"),
        data.get("manual"),
        data.get("message_id"),
        data.get("date"),
    )
    if not name_service or not date:
        await bot.delete_message(chat_id=message.from_user.id, message_id=wait_message.message_id)
        await message.message.answer(
            "Сессия записи устарела. Пожалуйста, начните запись заново, нажав «✍🏻Записаться»."
        )
        return
    transfer_action = False
    users = await select_user(message.from_user.id)
    logger.debug(f"Услуга {name_service}")
    logger.info(f"Пользователь {message.from_user.username} собирается подтвердить запись на {name_service} {date}")
    logger.debug(f"date: {date}\nname_service: {name_service}")
    date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    info = await data_base_book_user(date, name_service, message)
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
            alarm_uid_var,
        ) = (
            info.get("date"),
            info.get("service_type"),
            info.get("add_event_name"),
            info.get("add_event_username"),
            info.get("event_uid_var"),
            info.get("todo_uid_var"),
            info.get("second_alarm_uid"),
            info.get("daily_reminder_alarm_uid"),
            info.get("alarm_uid_var"),
        )
        stickers = [
            "CAACAgQAAxkBAAEKg2JlKDPkFGk4XcPrn7tA4W3014EcAQACfQADzjkIDSgZQLclD7jiMAQ",
            "CAACAgQAAxkBAAEKg2RlKDQdUbju_maPBw6yIoB3TSeX1gACRgADzjkIDe9b4VwEnUr4MAQ",
            "CAACAgQAAxkBAAEKhrplKt0owgryJsECn-8f0HeOJNIqPgACsgADzjkIDfFwEFWqXzndMAQ",
            "CAACAgQAAxkBAAEKhrxlKt08M6nHCnHYvB_KE2i-OQFbeQACNwADzjkIDYkSRQa-lhE4MAQ",
            "CAACAgQAAxkBAAEKhr5lKt3GdUI0ciEVKsza5JusVf9UAANYAAPOOQgNGExgGzL1CNMwBA",
        ]
        quantity_stickers = len(stickers)
        sticker = random.randint(0, quantity_stickers - 1)
        # date_prop = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
        await bot.delete_message(chat_id=message.from_user.id, message_id=wait_message.message_id)
        # await bot.send_message()
        if transfer_action is False:
            day, month_usr, week = (
                date.strftime("%d"),
                await translate_month(date.strftime("%B")),
                await weekday_translate(date.strftime("%A")),
            )
            await message.message.answer(
                f"Все прошло успешно, {message.from_user.first_name}! 🎉"
                f"\n\nТы записана на <b>{name_service}</b>\n🗓️<b>{day} {month_usr}\n{week}\n"
                f"🕑{date.strftime('%H:%M')}</b>",
                message_effect_id="5046509860389126442",
                reply_markup=key,
            )
        # await bot.set_message_reaction(chat_id=message.from_user.id, message_id=mes_needs_reaction.message_id,
        #                                reaction=[{"emoji": '❤'}], is_big=False)
        await message.message.answer_sticker(stickers[sticker])
        logger.debug("Начало добавления записи в календарь")
        event_ico, todo_ico = None, None
        try:
            event_ico, todo_ico = await add_event(
                message.from_user.id,
                date=date,
                service=service_type,
                name=add_event_name,
                username_user=add_event_username,
                uid_event=event_uid_var,
                uid_alarm_todo=alarm_uid_var,
                uid_todo=todo_uid_var,
                # uid_second_alarm=second_alarm_uid,
                daily_reminder_alarm_uid=daily_reminder_alarm_uid,
            )
        except Exception as e:
            logger.error(f"Ошибка добавления записи в календарь: {e}")
        logger.debug(
            f"date: {date}\nservice_type: {service_type}\nadd_event_name: {add_event_name}\n"
            f"add_event_username: {add_event_username}\nevent_uid_var: {event_uid_var}\ntodo_uid_var: {todo_uid_var}\n"
            f"alarm_uid_var: {alarm_uid_var}\ndaily_reminder_alarm_uid: {daily_reminder_alarm_uid}"
        )
        try:
            await delete_users_from_awaiting(message)
            logger.info(
                f"Пользователь был удален со списка ожидания id{message.from_user.id} @{message.from_user.username}"
                f" {message.from_user.full_name} в связи с тем, что он записался на {name_service} {date}"
            )
        except Exception as e:
            logger.info(
                f"Ошибка удаления списка ожидания id{message.from_user.id} @{message.from_user.username} "
                f"{message.from_user.full_name}. Ошибка {e}"
            )
            pass
        for admin in await admins_id():
            # if message.from_user.username is None:
            logger.info(f"Отправка сообщения админу о записи клиента {message.from_user.full_name} {users.phone}.")
            # if transfer_action is True:
            #     await bot.send_message(admin, f'{message.from_user.full_name} {users.phone} успешно перенес запись с {service_delete} '
            #                                   f'{day_delete} {month_delete} {time_delete} на <b>{name_service} {date}</b>')
            # else:
            day, month_usr, time, week = (
                date.strftime("%d"),
                await translate_month(date.strftime("%B")),
                date.strftime("%H:%M"),
                await weekday_translate(date.strftime("%A")),
            )
            await bot.send_message(
                admin,
                f"{message.from_user.full_name} {users.phone}"
                f" записался на {name_service} на {day} {month_usr} {time} {week}",
            )
            # await state.clear()
            # await bot.send_message(admin, f'{message.from_user.full_name} {users.phone}'
            #                               f' записался на {date} {month_name} {time}')
            # else:
            # if transfer_action is True:
            #     await bot.send_message(admin, f'{message.from_user.full_name} @{message.from_user.username} успешно перенес запись с {service_delete}'
            #                                   f' {day_delete} {month_delete} {time_delete} на <b>{name_service} {date} {month_name} {time}</b>')
            # else:
            # await bot.send_message(admin, f'{message.from_user.full_name} @{message.from_user.username} {user}'
            #                                   f' записался на {name_service} на {date.strftime("%d %B %H:%M")}')
        logger.info(
            f"Пользователь {message.from_user.username} успешно подтвердил запись на {name_service} {date.strftime('%d %B %H:%M')}"
        )
        await redis_prop.delete(f"user_id:{message.from_user.id}")
        await state.clear()
        await state.set_state(UserStates.add_calendar_device)
        await state.update_data(add_calendar_device=f"{event_ico};{todo_ico}")
    else:
        stickers_prop = await select_option(2)
        if stickers_prop.status is True:
            await bot.send_sticker(
                message.from_user.id, sticker="CAACAgEAAxkBAAEK_MRlgEoPe3Lo1_FyBCm5rGqD8nG4lAACswAD9u8uLa1KGyuY6_-uMwQ"
            )
        mes_unlucky = await message.message.answer(
            f"К сожалению, место на данное время {date} уже кто-то занял. Попробуйте снова"
        )
        await bot.set_message_reaction(message.from_user.id, mes_unlucky.message_id, [{"emoji": "🙉"}])
        logger.warning(
            f"Пользователь id {message.from_user.id} {message.from_user.username} {message.from_user.full_name} "
            f'получил "Скорее всего, место на данное время {date} уже кто-то занял. Попробуйте снова"'
        )
    # return


@dp.callback_query(F.data == "cancel")
async def cancel(message: types.CallbackQuery, state: FSMContext):
    logger.debug(f"Пользователь {message.from_user.username} отменил действие")
    await state.clear()
    await message.answer("Отменено")
    try:
        await message.message.delete()
    except Exception as e:
        logger.info(
            f'id_user {message.from_user.id} {message.from_user.username}При отмене действия "cancel" ошибка {e}'
        )
        # Если сообщение Telegram server says - Bad Request: message can't be deleted for everyone, то это связано с тем, что пытается  удалиться старое 48 часов+ сообщение


@dp.message(CommandStart())
async def start_command(message: types.Message, state: FSMContext, command: CommandObject):
    await state.clear()
    logger.debug("СТАРТ")
    # await create_tables()
    id_partner = command.args
    logger.debug(f"id_partner {id_partner}")
    kb_users = [
        [types.KeyboardButton(text="✍🏻Записаться")],
        [types.KeyboardButton(text="📕Мои записи")],
        # [types.KeyboardButton(text='🌟Anastasi AI🌟 [debug_mode]')]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb_users, resize_keyboard=True)
    user = await select_user(message.from_user.id)
    # logger.debug(f'user {user}')
    # logger.debug(f'user.username {user.username}')
    if user is None:
        logger.info(
            f"Новый пользователь! @{message.from_user.username} {message.from_user.full_name}. ID_PARTNER: {id_partner}"
        )
        await send_telegram(
            f"Новый пользователь! @{message.from_user.username} {message.from_user.full_name}. ID_PARTNER: {id_partner}"
        )
        await register_client(message)
        if id_partner is not None and id_partner.isdigit():
            check_partner = await select_partner(int(id_partner))
            if check_partner is not None:
                await record_partner_user_table(message.from_user.id, int(id_partner))
                # name_partner = await get_params_partner_by_id(int(id_partner))
                logger.info(f"Признак партнера {check_partner.partner} записан")
        # except Exception as e:
        #     logger.info(f'Ошибка добавления признака партнера as {e}')
        for admin in await admins_id():
            try:
                await bot.send_message(
                    admin, f"<b>Новый пользователь!</b> @{message.from_user.username} {message.from_user.full_name}"
                )
            except Exception as e:
                logger.info(f"Ошибка при новом пользователе, отправке админу сообщения {e}")

        get_start_message = await select_prop(7)
        start_text = get_start_message.options if get_start_message is not None else "Добро пожаловать!"

        # await message.answer(f'{await greetings()}\nЯ мастер Анастасия 💁🏻‍♀️\nМоя задача - делать тебя немного счастливее\n'
        #                      f'Приходи, сделаем идеальные ногти!🫶🏻🤗\n\nЗдесь вы сможете:\n\n ✍🏻Записаться\n'
        #                      f'📕Просмотреть свои актуальные записи\n🔁Удалять и переносить записи (нежелательно)😊\n'
        #                      f'Добавить предстоящую запись в календарь в один клик в календарь твоего устройства\n'
        #                      f'🧠Получить дизайн для маникюра от нейросети'
        #                      f'\n🤖Получить напоминание о записи, проложить маршрут до мастера и запросить советы по '
        #                      f'уходу за ногтями от нейросети и много другое!\n',
        #                      reply_markup=keyboard)

        await message.answer(f"{await greetings()}\n{start_text}", reply_markup=keyboard)

        stickers_prop = await select_option(2)
        if stickers_prop.status is True:
            await message.answer_sticker(r"CAACAgQAAxkBAAEKg0JlKDGnfKT27t_v8OR1nXon4lJ2vAACawADzjkIDVlm6mN2kkvQMAQ")
        # user_check = await select_user(message.from_user.id)
        # if message.from_user.username is None and user_check.phone == '':
        #     logger.info(f'Пользователь id {message.from_user.id} {message.from_user.full_name} без юзернейма. Прошу номер телефона...')
        #     builder = ReplyKeyboardBuilder()
        #     builder.row(types.KeyboardButton(text="Поделиться номером телефона", request_contact=True))
        #     await message.answer(
        #         'Ой! У вас отсутствует username. Поэтому, чтобы иметь возможность связаться с тобой и записаться, нажмите кнопку '
        #         '"Поделиться номером телефона"', one_time_keyboard=True,
        #         reply_markup=builder.as_markup(resize_keyboard=True),
        #         input_field_placeholder='Нужен номер телефона')
        #     return
    else:
        stickers = [
            "CAACAgQAAxkBAAEKg2JlKDPkFGk4XcPrn7tA4W3014EcAQACfQADzjkIDSgZQLclD7jiMAQ",
            "CAACAgQAAxkBAAEKg2RlKDQdUbju_maPBw6yIoB3TSeX1gACRgADzjkIDe9b4VwEnUr4MAQ",
            "CAACAgQAAxkBAAEKhrplKt0owgryJsECn-8f0HeOJNIqPgACsgADzjkIDfFwEFWqXzndMAQ",
            "CAACAgQAAxkBAAEKhrxlKt08M6nHCnHYvB_KE2i-OQFbeQACNwADzjkIDYkSRQa-lhE4MAQ",
            "CAACAgQAAxkBAAEKhr5lKt3GdUI0ciEVKsza5JusVf9UAANYAAPOOQgNGExgGzL1CNMwBA",
        ]
        quantity_stickers = len(stickers)
        logger.debug(f"quantity_stickers {quantity_stickers}")
        sticker = random.randint(0, quantity_stickers - 1)
        logger.debug(f"stcker {sticker}")
        stickers_prop = await select_option(2)
        if stickers_prop.status is True:
            await message.answer_sticker(stickers[sticker])
        await message.answer("Состояния сброшены. Кнопки обновлены", reply_markup=keyboard)
    for admim in await admins_id():
        if message.from_user.id == admim:
            kb = [
                [types.KeyboardButton(text="✍🏻Записаться"), types.KeyboardButton(text="📕Мои записи")],
                # [types.KeyboardButton(text='🌟Anastasi AI🌟 [debug_mode]')],
                [types.KeyboardButton(text="📅 Клиенты сегодня"), types.KeyboardButton(text="📅 Клиенты завтра")],
                [types.KeyboardButton(text="👥 Список клиентов"), types.KeyboardButton(text="🆓 Свободные места")],
                [types.KeyboardButton(text="📣 Рассылка")],
                [types.KeyboardButton(text="🚫 Черный список"), types.KeyboardButton(text="🗑️ Удалить место/запись")],
                [types.KeyboardButton(text="🛎️ Услуги"), types.KeyboardButton(text="➕ Добавить место")],
                [types.KeyboardButton(text="📝 Записать пользователя")],
                [types.KeyboardButton(text="💲 Прайс настройки")],
                [types.KeyboardButton(text="📸 Портфолио настройки")],
                # [types.KeyboardButton(text='Выгрузить логи')],
                # [types.KeyboardButton(text='Выгрузить базу данных')],
                # [types.KeyboardButton(text='Статистика 📊')],
                [types.KeyboardButton(text="⚙️ Опции")],
                # [types.KeyboardButton(text='Еще')]
            ]
            keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
            await message.answer("Кнопки обновлены", reply_markup=keyboard)
            return


# @dp.message(F.text == '🎉 Итоги года 🎉')
# async def year_res(message: types.Message):
#     builder = InlineKeyboardBuilder()
#     builder.button(text='🎉 Итоги года 🎉', web_app=WebAppInfo(url=f'{os.getenv("SITE_APP")}'))
#     await bot.send_message(message.from_user.id, "✨🎉 1, 2, 3 — к тебе итоги года пришли! 🎉✨\n\n"
#                                                  "Узнай как ты провела красивый 2024 вместе со своим мастером",
#                            reply_markup=builder.as_markup())


@text_commands.message((F.text == "✍🏻Записаться"), flags={"chat_action": "typing", "rate_limit": {"rate": 5}})
# @dp.callback_query(F.data == 'back_service')
@text_commands.callback_query(F.data == "stepmonth_back_service")
@text_commands.callback_query(F.data.startswith("t;"))
# @dp.callback_query(Choose_service_type.filter())
async def recording(message: types.Message, state: FSMContext):
    # await state.clear()
    logger.info(f'Пользователь id {message.from_user.id} @{message.from_user.username} нажал "Записаться"')

    try:
        # data = await state.get_data() time, month_name, day
        time = message.data.split(";")[1]
        month_name = message.data.split(";")[2]
        day = message.data.split(";")[3]
        service = message.data.split(";")[4]
        await state.set_state(UserStates.transfer_cargo)
        await state.update_data(transfer_cargo=f"{time};{month_name};{day};{service}")
    except Exception as e:
        logger.debug(f"трансфера нет {e}")
        await state.clear()
    user = await select_user(message.from_user.id)
    if user.phone == "" and message.from_user.username is None:
        builder = ReplyKeyboardBuilder()
        builder.row(types.KeyboardButton(text="Поделиться номером телефона", request_contact=True))
        await message.answer(
            "Прежде чем записаться, понадобится номер телефона", reply_markup=builder.as_markup(resize_keyboard=True)
        )
        return
    servicetypes = await select_servicetypes()
    ban_next_month, ban_current_month = await select_option(5), await select_option(8)
    logger.debug(f"if await select_free_spaces(False) == []: {await select_free_spaces(ban_next_month.status)}")
    if await select_free_spaces(ban_next_month.status) == []:
        await add_awaiting(message)
        await message.answer("На текущий момент нет свободных мест. Пожалуйста, попробуйте позже")
        return
    if ban_current_month.status is True:
        logger.warning(
            f"Пользователь {message.from_user.id} не смог записаться так как выставлена блокировка на текущий месяц"
        )
        await message.answer("На данный момент запись приостановлена. Свяжитесь с администратором")
        return
    buttons = []
    for service_type in servicetypes:
        buttons.append(
            [
                types.InlineKeyboardButton(
                    text=f"{service_type.name}",
                    callback_data=Cst(
                        name=service_type.name, price=int(service_type.price), manual=False, action="None"
                    ).pack(),
                )
            ]
        )
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await bot.send_message(
        message.from_user.id, f"{await greetings()} \n\nПожалуйста, выбери услугу", reply_markup=keyboard
    )


@text_commands.message(F.text == "📕Мои записи")
async def mybooks(message: types.Message, state: FSMContext):
    # mes = await message.answer('HI!')
    # await bot.set_message_reaction(chat_id=message.from_user.id, message_id=mes.message_id, reaction=[{"emoji": '❤'}], is_big=True)
    # return
    logger.info(
        f'Пользователь id {message.from_user.id} {message.from_user.username} {message.from_user.full_name} выбрал "мои записи"'
    )
    await send_telegram(
        f'Пользователь id {message.from_user.id} {message.from_user.username} {message.from_user.full_name} выбрал "мои записи"'
    )
    buttons, books_props, books_props_finish = [], [], []
    books_of_users = await select_book_user(message.from_user.id)
    for book in books_of_users:
        # month_name = await month_eng_to_rus(table_i.__tablename__)
        # book.date
        day, month_usr, week = (
            book.date.strftime("%d"),
            await translate_month(book.date.strftime("%B")),
            await weekday_translate(book.date.strftime("%A")),
        )
        buttons.append(
            [
                types.InlineKeyboardButton(
                    text=f"🗓️{day} {month_usr} 🕑{book.date.strftime('%H:%M')}",
                    callback_data=f"books;{book.date.strftime('%Y-%m-%d %H:%M:%S')}",
                )
            ]
        )
        logger.info(
            f"Запись пользователя id {book.user_id} @{book.username} на {book.date.strftime('%d %B')} на 🕑{book.date.strftime('%H:%M')}"
        )
    if buttons == []:
        await message.answer("У вас еще нет записей. Самое время записаться!")
        # await send_telegram(f'У пользователя {message.from_user.id} {message.from_user.username} {message.from_user.full_name} нет записей')
        return
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("<b>📌Выберите интересующую запись ниже</b>", reply_markup=keyboard)


# @dp.message((F.from_user.id.in_({config.admins_id[0], config.admins_id[1]})) & (F.text == 'Рассылка'))
