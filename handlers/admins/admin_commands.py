import os

from handlers.commands import text_commands
from loader import logger

from aiogram import types, Router
from aiogram.filters import Command
from aiogram.types import FSInputFile
from pathlib import Path

from vobject import vCard

from get_path import get_png_files, get_path_without_price
from handlers.chanel import send_telegram
from loader import dp, bot
from utils.db_api.db_quick_commands import get_location_db, select_prop, select_user, get_location_name, select_option
from aiogram.utils.media_group import MediaGroupBuilder

admin_commands_router = Router()

# @admin_commands_router.message(F.from_user.id.in_({await select_blacklist()}))
# async def for_blacklist_users(message: types.Message):
#     logger.info(f'Попытка воспользоваться ботом пользователь из черного списка {message.from_user.username}')
#     return

# @admin_commands_router.message(Command('office'))
@text_commands.message(Command('office'))
async def office(message: types.Message):
    logger.info(f'Запрос на адрес от {message.from_user.username}')
    await send_telegram(f'Запрос на адрес от {message.from_user.username}')
    location = await get_location_db()
    location_name = await get_location_name()
    logger.debug(f'location {location.options}\nlocation name {location_name.options}')
    # latitude, longitude = float(str(location.options).split(', ')[0]), float(str(location.options).split(' ')[1])
    # latitude, longitude = float('38.203119'), float('55.839553')

    latitude, longitude = float(os.getenv('LOCATION').split(',')[0]), float(os.getenv('LOCATION').split(',')[1])
    await message.answer_venue(latitude=latitude, longitude=longitude, title=f'Студия {os.getenv("SCHEMA")}',
                               address=location_name.options)
    # await message.answer('Адрес:\n\nБаранова с11, второй этаж 👣. Вывеска AN')
    # await message.answer_location(latitude, longitude)


# @admin_commands_router.message(Command('heeeeeelp'))
@text_commands.message(Command('heeeeeelp'))
async def contact(message: types.Message):
    if message.from_user.username is None:
        user = await select_user(message.from_user.id)
        logger.info(f'Запрос на помощь от {user.name} {user.phone}')
        await send_telegram(f'Запрос на помощь от {user.name} {user.phone}')
    else:
        logger.info(f'Запрос на помощь от {message.from_user.username}')
        await send_telegram(f'Запрос на помощь от {message.from_user.username}')
    stickers = ['CAACAgQAAxkBAAEKmqllOQwhnVpXaOs34u7oB-tV7Bi-QwAChwADzjkIDXPmb1wmU8RDMAQ']
    # await message.answer('<b>Как записаться через 🤖</b>\n\n'
    #                     '<b>|Записаться ✍🏻|</b> ➡️ выбор услуги ➡️ на текущий/следующий ➡️ выбор нужного окна ➡️ подтверждение ✅ готово!\n\n'
    #                     '<b>Как удалить запись ❌</b>\n\n'
    #                     '<b>|Мои записи 📕|</b> ➡️ выбор окна которое хотите удалить➡️удалить запись ✅ готово!\n\n'
    #                     '<b>Как перенести запись 🔁</b>'
    #                     '<b>|Мои записи 📕|</b> ➡️ выбор окна которое хотите изменить ➡️ выбор услуги ➡️ выбор нужного окна из актуального списка ➡️ подтверждение ✅ готово!'
    #                     '<b>Меню 📌</b>\n\n'
    #                     'Тут вы можете посмотреть малую часть моего портфолио, ознакомиться с прайсом, уточнить адрес и '
    #                     'связаться со мной при необходимости 💁🏻‍♀️\n'
    #                     'Если вдруг 🤖 заболел и не отвечает на ваши команды - попробуйте воспользоваться кнопкой'
    #                     '|перезапустить бота|')
    await message.answer('Как записаться через бота 🤖:\n\n1. Выберите услугу.\n2. Выберите дату на текущий или '
                         'следующий период.\n3. Найдите подходящее время.\n4. Подтвердите запись ✅.\nГотово!\n\n'
                         'Как удалить запись ❌:\n1. Перейдите в раздел "Мои записи 📕".\n'
                         '2. Выберите запись, которую хотите отменить.\n3. Подтвердите удаление записи ✅.\n'
                         'Готово!')
    # \n\nКак перенести запись 🔁:\n1. Перейдите в раздел "Мои записи 📕".\n'
    #                      '2. Выберите запись, которую хотите изменить.\n3. Выберите новую услугу (если нужно).\n'
    #                      '4. Найдите удобное время в актуальном списке.\n5. Подтвердите изменение записи ✅. \n\nГотово!')
    await message.answer('Меню 📌:\n\nЗдесь вы можете:\n\n1.Просмотреть часть моего портфолио.\n2. Ознакомиться с прайс-листом.\n'
                         '3. Узнать адрес студии и связаться со мной при необходимости 💁🏻‍♀️.\n\nЕсли бот 🤖 вдруг перестал '
                         'отвечать, попробуйте воспользоваться кнопкой "Перезапустить бота".')

# @admin_commands_router.message(Command('price'))
@text_commands.message(Command('price'))
async def price(message: types.Message):
    if message.from_user.username is None:
        user = await select_user(message.from_user.id)
        logger.info(f'Запрос на прайс от {user.name} {user.phone}')
        await send_telegram(f'Запрос на прайс от {user.name} {user.phone}')
    else:
        logger.info(f'Запрос на прайс от {message.from_user.username}')
        await send_telegram(f'Запрос на прайс от {message.from_user.username}')
    media_group = MediaGroupBuilder(caption="Прайс")
    # path_to_price = Path('price_manicure.png')
    png_files = await get_png_files('media')
    for file in png_files:
        path = await get_path_without_price('media')
        file_inp = FSInputFile(Path(path, file))
        logger.debug(f'file_inp {file_inp}')
        media_group.add_photo(file_inp)
    logger.debug(f'media_group {media_group}')
    await bot.send_media_group(message.from_user.id, media=media_group.build())

# @admin_commands_router.message(Command('portfolio'))
@text_commands.message(Command('portfolio'))
async def portfolio_def(message: types.Message):
    logger.info(f'Запрос на портфолио от {message.from_user.username}')

    png_files = await get_png_files('portfolio')
    batch_size = 10  # максимальное количество элементов в одной группе

    # Разделяем файлы на группы по 10 элементов
    for i in range(0, len(png_files), batch_size):
        media_group = MediaGroupBuilder(caption="Портфолио")
        path = await get_path_without_price('portfolio')

        for file in png_files[i:i + batch_size]:
            logger.debug(f'file {file}')
            file_inp = FSInputFile(Path(path, file))
            media_group.add_photo(file_inp)

        await bot.send_media_group(message.from_user.id, media=media_group.build())

    # media_group = MediaGroupBuilder(caption="портфолио")
    # while n <= 10:
    #     media_group.add_photo(FSInputFile(Path('media', 'portfolio', f'nail{n}.jpg')))
    #     n += 1
    # await bot.send_media_group(message.from_user.id, media=media_group.build())

# @admin_commands_router.message(Command('contact'))

# @dp.message(Command('calendar_ios'))
# async def show_calendar(message: types.Message):
#     logger.info(f'Запрос на СИНХРОНИЗАЦИЮ календаря от {message.from_user.id} {message.from_user.username}')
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

                # video_instruction = FSInputFile(Path('IMG_6255.MP4'))
                # await message.message.answer_video(video_instruction,
                #    caption=f'{caldav_text_anounce}\n\n'
                #                               f'Для подключения: Настройки -> Календарь -> Учетные записи -> '
                #                               f'Добавить учетную запись -> Другое -> Учетная запись CalDAV\n'
                #                               f'<b>Сервер</b>: calendar.example.com\n'
                #                               f'<b>Пользователь</b>: <i>{line.split(":")[0]}</i>\n'
                #                             f'<b>Пароль</b>: <i>{line.split(":")[1]}</i>\n')

@text_commands.message(Command('contact'))
async def contacts(message: types.Message):
    vob = vCard()
    vob.add('FN').value = 'Мастер по маникюру.'
    vob.add('N').value = os.getenv('MASTER_NAME', 'Мастер')
    vob.add('phone').value = os.getenv('MASTER_PHONE', '')
    vob.add('Instagram').value = os.getenv('MASTER_INSTAGRAM', '')
    vob.add('Telegram').value = os.getenv('MASTER_TELEGRAM', '')
    vob.add('ORG').value = os.getenv('MASTER_SITE', '')
    vob.add('ORG').value = os.getenv('MASTER_SITE', '')

    # vob_lines = vob.
    # for vob_line in vob:
    #     vob_line
    # vcard = await create_vobject()
    get_phone = await select_prop(2)
    name = await select_prop(4)
    # logger.debug(f'VCARD\n{vob.prettylogger.debug()}')
    stickers_prop = await select_option(2)
    if stickers_prop.status is True:
        await message.answer_sticker('CAACAgIAAxkBAAEKnPJlOsLwEeiUwpi08D91WyFSRz5_fQACJAADFHVnFY6YvLanN1IxMAQ')
    await message.answer_contact(get_phone.options, name.options, 'Мастер', vcard=f'BEGIN:VCARD\nVERSION:3.0\nFN:{os.getenv("MASTER_NAME", "Мастер")}\n'
                                                                                 f'N:{os.getenv("MASTER_NAME", "Мастер")}\nPHONE:{os.getenv("MASTER_PHONE", "")}\nINSTAGRAM: {os.getenv("MASTER_INSTAGRAM", "")}\nTELEGRAM: {os.getenv("MASTER_TELEGRAM", "")}\n'
                                                                                 f'LINK: {os.getenv("MASTER_SITE", "")}\nEND:VCARD')
    await message.answer(f'<b>Контакты</b> 📲: {name.options} телефон {get_phone.options}\n')
