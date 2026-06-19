import io
import json

from aiogram import F, Router, types
from aiogram.filters.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from data.config import admins_id
from get_path import get_path_prices, get_path_without_price
from handlers.chanel import send_telegram
from handlers.commands import UserStates
from handlers.schedulers.tech_func import count_objects_in_folder, get_text_location

# from aiogram.handlers import
from loader import bot, dp, logger
from utils.db_api.db_quick_commands import (
    add_to_blacklist,
    delete_image_by_id,
    out_from_blacklist,
    record_phone,
    record_to_autoopen,
    register_client_by_admin,
    select_user,
    update_location_details,
    update_master_location,
    update_start_command,
)
from utils.db_api.schemas.user import Images, async_session

admin_states_router = Router()


# locale.setlocale(
#     category=locale.LC_ALL,
#     locale="Russian"  # Note: do not use "de_DE" as it doesn't work
# )
class AdminStates(StatesGroup):
    autoopen_book, change_location, change_greetings = State(), State(), State()


@admin_states_router.callback_query(AdminStates.autoopen_book)
async def autoopen(message: types.Message):
    await record_to_autoopen(message.text)
    await message.answer(f"Успешно! Значение изменено на {message.text}")
    return


@admin_states_router.message(UserStates.change_price)
async def change_price_callback(message: types.Message, state: FSMContext):
    if message.photo:
        logger.info(f"Пользователь id {message.from_user.id} {message.from_user.username} загрузил свое фото")
        # photo_name = f'price'
        folder_count = await get_path_without_price(mode="media")
        res = await count_objects_in_folder(folder_count)
        photo_name = f"price_{res}.png"
        # file_name = Path('backend', 'media', 'price', photo_name)
        await bot.download(message.photo[-1], destination=await get_path_prices(photo_name, "price"))

        file_bytes = io.BytesIO()
        await bot.download(message.photo[-1], destination=file_bytes)
        file_bytes.seek(0)
        binary_data = file_bytes.read()
        # Сохраняем бинарные данные в БД
        async with async_session() as session:
            new_photo = Images(image_data=binary_data, image_name=photo_name, image_type="price")
            session.add(new_photo)
            await session.commit()

        await message.answer("Прайс обновлен")
        # await state.set_state(UserStates.mode_ai)
        # json_data = {'photo_name': photo_name,
        #              'file_name': file_name}
        # await state.update_data(mode_ai=json_data)


@admin_states_router.callback_query(F.data.startswith("settings_add"))
async def settings_add_callback(message: types.CallbackQuery, state: FSMContext):
    await message.answer("settings_add")
    if message.data.split("_")[2] == "location":
        await message.answer("Пришлите местоположение вашего бизнеса")
        await state.set_state(AdminStates.change_location)
    elif message.data.split("_")[2] == "greetings":
        await message.answer("Введите приветствие")
        await state.set_state(AdminStates.change_greetings)


@admin_states_router.message(F.location, AdminStates.change_location)
async def change_location_callback(message: types.Message, state: FSMContext):
    longitude = message.location.longitude
    latitude = message.location.latitude
    text_location = await get_text_location(longitude, latitude)
    await update_master_location(f"{longitude}, {latitude}")
    await update_location_details(text_location)
    await message.answer("Ваше местоположение изменено на " + text_location)


@admin_states_router.message(AdminStates.change_greetings)
async def change_greetings_callback(message: types.Message, state: FSMContext):
    await update_start_command(message.text)
    await message.answer(f"Ваше приветствие пользователю изменено на \n\n{message.text}")
    await state.clear()


@admin_states_router.message(UserStates.change_portfolio)
async def portfolio_change_portfolio(message: types.Message):
    if message.photo:
        logger.info(f"Пользователь id {message.from_user.id} {message.from_user.username} загрузил свое фото")
        # photo_name = f'price'
        folder_count = await get_path_without_price(mode="portfolio")
        res = await count_objects_in_folder(folder_count)
        photo_name = f"portfolio{res}.png"
        # file_name = Path('backend', 'media', 'price', photo_name)
        await bot.download(message.photo[-1], destination=await get_path_prices(photo_name, "portfolio"))

        file_bytes = io.BytesIO()
        await bot.download(message.photo[-1], destination=file_bytes)
        file_bytes.seek(0)
        binary_data = file_bytes.read()
        # Сохраняем бинарные данные в БД
        # print(f'file_bytes {file_bytes}')
        # print(f'binary_data {binary_data}')
        async with async_session() as session:
            new_photo = Images(image_data=binary_data, image_name=photo_name, image_type="portfolio")
            session.add(new_photo)
            await session.commit()

        await message.answer("Портфолио обновлено")


# @admin_states_router.callback_query(F.data == 'portfolio_delete')
# async def price_delete_func(message: types.CallbackQuery):
#     photo = message.message.photo[-1]
#     file_id = photo.file_id
#     file_info = await bot.get_file(file_id)
#     downloaded_file = await bot.download_file_by_id(file_info.file_path)
#     with open(f'{file_info.file_path}.jpg', 'wb') as new_file:
#         new_file.write(downloaded_file)
#     await message.message.reply_photo(open(f'{file_info.file_path}.jpg', 'rb'))
#     os.remove(f'{file_info.file_path}.png')


@admin_states_router.callback_query(F.data.startswith("portfolio"))
async def media_callback(message: types.CallbackQuery):
    image_id = message.data.split(";")[1]
    logger.debug(f"image_id {image_id}")
    # Фото хранятся в БД (таблица Images); удаляем строку по первичному ключу
    if await delete_image_by_id(int(image_id)):
        logger.debug(f"Фото id {image_id} удалено пользователем {message.from_user.username}")
        await message.message.delete()
        await message.answer("Фото успешно удалено", show_alert=True)
    else:
        logger.debug(f"Фото id {image_id} не найдено. Пользователь {message.from_user.username}")
        await message.answer("Ошибка! Фото не найдено", show_alert=True)


@dp.message(F.contact)
async def handel_phone(message: types.Message):
    get_contact = json.loads(message.json())
    user_id_contact = get_contact.get("contact").get("user_id")
    builder = InlineKeyboardBuilder()
    if message.from_user.id == user_id_contact:
        await send_telegram(
            f"Пользователь {message.from_user.full_name} id{message.from_user.id} подтверждил номер телефона\n"
            f"Его номер {message.contact.phone_number}"
        )
        await record_phone(message)
        logger.info(f"Пользователь {message.from_user.full_name} id{message.from_user.id} подтвердил номер телефона")
        # await message.answer('Спасибо! Теперь вы можете использовать весь функционал бота')
    elif message.from_user.id in await admins_id():
        logger.debug(f"contact user id {message.contact.user_id}")
        blacklist_get = await select_user(message.from_user.id)
        builder.button(text="✍🏻 Записать", callback_data=f"adm_conf;record;{message.contact.user_id}")
        builder.button(text="📕 Записи", callback_data=f"adm_conf;watch;{message.contact.user_id}")
        if blacklist_get.blacklist_status is True:
            builder.button(text="🔓 Разблокировать", callback_data=f"user_unlock_{message.contact.user_id}")
        else:
            builder.button(text="🔒 Заблокировать", callback_data=f"user_lock_{message.contact.user_id}")
        builder.adjust(1)
        # buttons = [[types.InlineKeyboardButton(text='✍🏻 Записать',
        #                                        callback_data=f'adm_conf;record;{message.contact.user_id}')],
        #            [types.InlineKeyboardButton(text=if blacklist_get.blacklist_status )]]
        # [types.InlineKeyboardButton(text='📕 Записи', callback_data='admin')]]
        # key = types.InlineKeyboardMarkup(inline_keyboard=builder.as_markup())
        await message.answer(
            f"Выберите действие для @{message.forward_from.username} {message.forward_from.full_name}",
            reply_markup=builder.as_markup(),
        )
        await register_client_by_admin(
            message.forward_from.id, message.forward_from.username, message.forward_from.full_name
        )
    else:
        logger.info("Дан номер, который не соответствует пользовтелю")
        # await message.answer('Хм, зачем мне это?')
        return
    kb_users = [[types.KeyboardButton(text="✍🏻Записаться")], [types.KeyboardButton(text="📕Мои записи")]]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb_users, resize_keyboard=True)
    await message.answer(
        "Отлично!💥 \nТеперь вы сможете записаться. Воспользуйтесь кнопками для записи ниже", reply_markup=keyboard
    )


@dp.callback_query(F.data.startswith("user_"))
async def user_manual_admin(message: types.CallbackQuery, state: FSMContext):
    if message.from_user.id not in await admins_id():
        logger.warning(f"Попытка вызова админ-действия user_* со стороны id {message.from_user.id}")
        return
    action, user_id = message.data.split("_")[1], int(message.data.split("_")[2])
    user = await select_user(user_id)
    if action == "lock":
        await add_to_blacklist(user_id)
        await message.message.answer(f"Клиент @{user.username} {user.phone} успешно заблокирован")
    elif action == "unlock":
        await out_from_blacklist(user_id)
        await message.message.answer(f"Клиент @{user.username} {user.phone} успешно разблокирован")
