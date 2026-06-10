import random, aiohttp
from pathlib import Path

from aiogram.types import FSInputFile, URLInputFile

from handlers.commands import UserStates
from loader import dp, bot
from utils.db_api.db_quick_commands import *
from aiogram import types, Dispatcher, Router, F, flags
from datetime import datetime
from data import config
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from handlers.filters import ChatActionMiddleware, BooksCallback

typying = Router()
typying.message.middleware(ChatActionMiddleware())



@typying.message(F.text == '👥 Список клиентов', flags={'long_operation': 'typing'})
async def getting_clients(message: types.Message):
    logger.info(f'Был запрошен список клиентов от {message.from_user.username}')
    await send_telegram(f'Был запрошен список клиентов от {message.from_user.username}')
    for admin in await admins_id():
        if message.from_user.id == admin:
            schedule = await get_clients_all()
            print(f'schedule {schedule}')
            if schedule != '':
                text = f'Список клиентов\n\n{schedule}'
                for x in range(0, len(text), 4086):
                    mess = text[x: x + 4086]
                    await message.answer(mess, parse_mode='HTML')
            else:
                await message.answer('Нет записей')

@typying.message(F.text.startswith('чат'), flags={'long_operation': 'typing'})
async def reincornation_chatgpt(message: types.Message):
    if not config.ENABLE_AI:
        return await message.answer('Функция ИИ сейчас отключена.')
    logger.info(f'Запрос к chatgpt от {message.from_user.username}')
    parts = message.text.split(';', 1)
    if len(parts) < 2 or not parts[1].strip():
        await message.answer('Чтобы задать вопрос, напишите: чат;ваш вопрос')
        return
    mes = parts[1]
    async with aiohttp.ClientSession() as session:
        proxy_auth = aiohttp.BasicAuth(str(os.getenv('USER_PROXY')), os.getenv('PASSWORD_PROXY'))
        data = {"model": "gpt-3.5-turbo",
                "messages": [
                    # {
                    #   "role": "system",
                    #   "content": "You are a helpful assistant."
                    # },
                    {
                        "role": "user",
                        "content": f"{mes}"
                    }
                ]
                }
        headers = {'Content-Type': 'application/json',
                   "Authorization": f"Bearer {str(os.getenv('OPENAI_API_KEY'))}"}
        # json_body = await
        async with session.post("https://api.openai.com/v1/chat/completions",
                               proxy=os.getenv('OPENAI_PROXY_URL') or None,
                                json=data,
                               proxy_auth=proxy_auth,
                                headers=headers) as resp:
            logger.debug(await resp.text())
            datas = await resp.json()
            total = datas.get('choices')[0].get('message').get("content")
            resp = total.encode('utf-8').decode()
            logger.debug(f'total {resp}')
            return await message.answer(f'{resp}')

async def send_image_to_nails_ai(id, username, name, phone, file_name, photo_name, idea, random_status):
    async with aiohttp.ClientSession() as session:
        url = f"{os.getenv('NAILS_AI_URL', 'https://ai.example.com')}/upload_image/"
        params = {
            "user_id": id,
            "username": username,
            'name': name,
            'phone': phone,
            "prompt": idea,
            "random": random_status,
            'referer': os.getenv('MASTER_SITE', 'example.com')
        }
        logger.debug(f'file_name {file_name}')
        # files = {"photo": (
        # photo_name, open(file_name, "rb"), "image/png")}
        data = aiohttp.FormData()
        files = {
            'photo': open(file_name, "rb")
        }

        data.add_field('photo',
                       files['photo'],
                       filename=photo_name,
                       content_type='image/png')

        # Добавление параметров в тело запроса
        for key, value in params.items():
            data.add_field(key, str(value))
        async with session.post(url, data=data) as response:
            response_cargo = await response.json()
            logger.debug(f'response_cargo {response_cargo}')
            photo_name_response = response_cargo.get('photo_name')
            # photo_url = await get_image(id, username, photo_name_response)
            photo_url = f"{os.getenv('NAILS_AI_URL', 'https://ai.example.com')}/image/{photo_name_response}"
            image_from_url = URLInputFile(photo_url)
            return response_cargo, image_from_url
            # await bot.send_photo(id, image_from_url, caption=str(response_cargo), reply_markup=builder.as_markup())
            # logger.debug(response_cargo)


async def get_image(id, usernamem, image_name):
    async with aiohttp.ClientSession() as session:
        url = f"{os.getenv('NAILS_AI_URL', 'https://ai.example.com')}/image/{image_name}"
        async with session.get(url) as response:
            response_cargo = await response.json()
            logger.debug(response_cargo)


"""                                       КОНЦЕ МОУДЛЯ                                                             """

@typying.callback_query(F.data == 'Anastasi AI')
@typying.message(F.text == '🌟Anastasi AI🌟 [debug_mode]', flags={'long_operation': 'typing'})
async def greet_ai(message: types.Message, state: FSMContext):
    if await select_option(7) is False and await select_prop(3):
        await message.answer('К сожалению, Anastasi AI на данный момент недоступна')
        return
    buttons = []
    logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} обратился к Anastasi AI')
    buttons.append([types.InlineKeyboardButton(text=f'Случайный дизайн ❓', callback_data=f'ai_random'),
                   types.InlineKeyboardButton(text='ИИдея 🤔', callback_data='ai_idea'),
                    types.InlineKeyboardButton(text='Завершить 🛑', callback_data='cancel')])
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer('Привет! Я виртуальный помощник Anastasi AI🤖\n\n'
                         'Я могу сгенерировать дизайн для ваших ногтей прямо на ваше фото руки. '
                         'Сейчас мы подберем вам классный маникюр💅🏻 \n\nДля начала пришлите мне фото вашей руки.\n',
                         # '<b>Случайный дизайн ❓</b>. На ваше фото будет сгенерирован случайная идея для маникюра\n'
                         # '<b>Идея 🤔</b>. Напишите мне свой вариант дизайна маникюра и мы примерим его под вашу руку.',
                         callback_data=keyboard)
    # await state.set_state(UserStates.mode_ai)
    await state.set_state(UserStates.photo_to_ai)



@typying.message(UserStates.photo_to_ai, flags={'long_operation': 'upload_photo'})
async def photo_to_ai(message: types.Message, state: FSMContext):
    # queue = asyncio.Queue(maxsize=1)
    # url_buttons = []
    # buttons = []
    if message.photo:
        logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} загрузил свое фото')
        photo_name = f'{message.from_user.id}_{datetime.now().date()}_{str(str(datetime.now().time().replace()).split(".")[0]).replace(":", "-")}.png'
        file_name = Path('users_photo', photo_name)
        # file_name = f'../users_photo/{photo_name}'
        await bot.download(message.photo[-1], destination=file_name)
        builder = InlineKeyboardBuilder()
        builder.button(text='Случайный дизайн ❓', callback_data=f'ai_random')
        builder.button(text='ИИдея 💡', callback_data='ai_idea')
        builder.button(text='Завершить 🛑', callback_data=f'cancel')
        builder.adjust(1)
        # buttons.append([types.InlineKeyboardButton(text=f'Случайный дизайн ❓', callback_data=f'ai_random'),
        #                 types.InlineKeyboardButton(text='Идея 🤔', callback_data='ai_idea')])
        # keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
        await message.answer(
            'Отлично! А теперь давайте выберем режим работы\n\n'
            '<b>Случайный дизайн ❓</b>. На ваше фото будет сгенерирована случайная идея для маникюра\n'
            '<b>ИИдея 💡</b>. Напишите мне свой вариант дизайна маникюра, и я примерю его под вашу руку.',
            reply_markup=builder.as_markup())
        await state.set_state(UserStates.mode_ai)
        json_data = {'photo_name': photo_name,
                     'file_name': file_name}
        await state.update_data(mode_ai=json_data)
        # files_name = await ai_nails_segmentation(file_name, photo_name, prompt='нежный синий матовый маникюр')
        # if queue.full() is not True:
        #     await queue.put(files_name)
        # else:
        #     await message.answer('Сервер перегружен. Попробуйте позднее')
        #     await state.clear()  # А может убрать?
        #     return
        # logger.debug(f'files_names {files_name}')
        # file_fsi = FSInputFile(files_name)
        # await message.answer_photo(file_fsi)
        '''Для отправки нескольких фото (нужен словарь)'''
        # media_group = MediaGroupBuilder(caption=f'Описание:')
        # for file in files_name:
        #     # url, caption = data.get('url'), data.get('revised_prompt')
        #     file_fsi = FSInputFile(Path('users_photo', file))
        #     media_group.add_photo(media=file_fsi)
        #     # url_buttons.append(url)
        # # logger.debug(f'total {datas}')
        # return await bot.send_media_group(message.from_user.id, media_group.build())
        # # await message.answer(datas)
        # # await state.set_state(UserStates.transfer_photo_to_ai)

    else:
        logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} нарушил требование загрузить фото')
        builder = InlineKeyboardBuilder()
        builder.button(text=f'Завершить 🛑', callback_data=f'cancel')
        await message.answer('Сфотографируйте, пожалуйста, ваши ногти 💅🏻 и отправьте фото боту или нажмите отменить, '
                             'чтобы завершить взаимодействие с ИИ', reply_markup=builder.as_markup())
        return

@typying.callback_query(F.data.startswith('ai_'), flags={'long_operation': 'upload_photo'})
async def ai_choose_mode(message: types.CallbackQuery, state: FSMContext):
    if not config.ENABLE_AI:
        return await message.answer('Функция ИИ сейчас отключена.', show_alert=True)
    data = await state.get_data()
    photo_name = data['mode_ai'].get('photo_name')
    file_name = data['mode_ai'].get('file_name')
    if message.data.split('_')[1] == 'random':
        facts_nail = ['Ногти состоят из четырех основных частей: матрицы, ногтевой пластины, ногтевой постели и кожи '
                      'вокруг ногтя (включая кутикулу). Клетки ногтей состоят из белка, называемого кератином, такого же, как в волосах. '
                      'Матрица, видимая на ногте как бледный полумесяц (лунула), играет важную роль в росте ногтей',
                      'Ногти растут примерно на 0,1 миллиметра в день, что составляет около 3-4 миллиметров в месяц. Однако скорость роста может меняться: '
                      'ногти растут быстрее днем и летом. Кроме того, ногти на больших пальцах руки растут быстрее, а у мужчин они растут быстрее, чем у женщин. Мизинец растет медленнее всех остальных ногтей.',
                      'На самом деле ногти не продолжают расти после смерти. Это оптическая иллюзия, вызванная сокращением кожи у основания ногтей, так как организм больше не подкачивает жидкости в ткани.',
                      'Цвет ногтей может изменяться в зависимости от состояния здоровья. Например, бледные ногти могут указывать на анемию, а желтые могут быть связаны с проблемами печени. Кроме того, ногти могут менять цвет из-за курения или употребления краски для ногтей.',
                      'Скорость роста ногтей не всегда одинакова. Летом, в сезон открытой обуви они растут быстрее, а зимой медленнее.',
                      'Ломкость ногтей может быть вызвана несколькими факторами. Вот некоторые из них:\n\n<b>Недостаток влаги:</b> Сухие ногти более склонны к ломкости. Убедитесь, что вы увлажняете ногти и кожу вокруг них, используя специальные кремы или масла для ногтей.\n\n'
                      '<b>Недостаток питательных веществ:</b> Недостаток важных питательных веществ, таких как биотин (витамин B7), цинк и железо, может привести к хрупкости ногтей. Включите в свой рацион продукты, богатые этими веществами, например, яйца, орехи, овсянку и рыбу.\n\n'
                      '<b>Частое воздействие воды:</b> Частое мытье рук и длительное пребывание в воде (например, при мытье посуды) может ослабить ногти и сделать их более ломкими. Постарайтесь использовать резиновые перчатки, чтобы защитить ногти от воздействия воды\n\n.'
                      '<b>Использование агрессивных химических средств:</b> Контакт с агрессивными химическими веществами, такими как отбеливатели, растворители и моющие средства, может повредить ногти и сделать их хрупкими. Носите перчатки при работе с такими веществами.\n\n'
                      '<b>Механические повреждения:</b> Частое использование ногтей для открывания упаковок, скребка или других механических действий может привести к ломкости. Постарайтесь быть более осторожными.',
                      'Вредная привычка грызть ногти однажды принесла пользу. Чтобы избавить от нее своих пациентов, стоматолог по имени Максвелл Лаппе в 1934 году придумал специальные пластинки, которые вскоре стали популярны как накладные ногти.',
                      'В 1920-30 годы широкое распространение получил лунный маникюр. Женщины опасались закрашивать ногти лаком полностью, считая, что полноценное покрытие не позволит им «дышать».']
        mes_props = await message.message.answer(f'Идет редактирование. Пожалуйста, подождите...\n\n{facts_nail[random.randint(0, len(facts_nail)-1)]}')
        logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} выбрал случайный режим генерации дизайна')
        prompts = ['bright purple manicure', 'bright gray manicure with a pattern', 'French manicure', 'matte green manicure',
                    'matte black manicure', 'matte pink manicure', 'nude manicure', 'french', 'glossy pink manicure',
                    "matte lilac manicure"]
        random_digit = random.randint(0, len(prompts)-1)
        # user_prop = await select_user(message.from_user.id)
        # await bot.send_chat_action(message.from_user.id, action='typing')
        await message.bot.send_chat_action(message.from_user.id, 'upload_photo', request_timeout=30)
        response_cargo, photo_url = await send_image_to_nails_ai(message.from_user.id, message.from_user.username,
                                                                 message.from_user.full_name, 'user_prop.phone',
                                                                 file_name, photo_name, idea=prompts[random_digit], random_status=True)
        await bot.delete_message(message.from_user.id, mes_props.message_id) #удаление сообщения о "идет редактирование..."
        builder = InlineKeyboardBuilder()
        builder.button(text=f'Случайный дизайн ❓', callback_data=f'ai_random')
        builder.button(text=f'ИИдея💡', callback_data=f'ai_idea')
        await message.message.answer_photo(photo_url, caption=str(response_cargo), reply_markup=builder.as_markup())
    elif message.data.split('_')[1] == 'idea':
        logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} выбрал мануальный режим маникюра')
        await message.message.answer('Отлично! Введите свою идею для маникюра/педикюра. Например "Белый матовый маникюр"')
        await state.set_state(UserStates.idea_to_ai)

@typying.message(UserStates.idea_to_ai, flags={'long_operation': 'upload_photo'})
async def idea_to_ai_func(message: types.Message, state: FSMContext):
    if not config.ENABLE_AI:
        return await message.answer('Функция ИИ сейчас отключена.')
    logger.info(f'Пользователь id {message.from_user.id} {message.from_user.username} идея: {message.text}')
    facts_nail = ['Ногти состоят из четырех основных частей: матрицы, ногтевой пластины, ногтевой постели и кожи '
                  'вокруг ногтя (включая кутикулу). Клетки ногтей состоят из белка, называемого кератином, такого же, как в волосах. '
                  'Матрица, видимая на ногте как бледный полумесяц (лунула), играет важную роль в росте ногтей',
                  'Ногти растут примерно на 0,1 миллиметра в день, что составляет около 3-4 миллиметров в месяц. Однако скорость роста может меняться: '
                  'ногти растут быстрее днем и летом. Кроме того, ногти на больших пальцах руки растут быстрее, а у мужчин они растут быстрее, чем у женщин. Мизинец растет медленнее всех остальных ногтей.',
                  'На самом деле ногти не продолжают расти после смерти. Это оптическая иллюзия, вызванная сокращением кожи у основания ногтей, так как организм больше не подкачивает жидкости в ткани.',
                  'Цвет ногтей может изменяться в зависимости от состояния здоровья. Например, бледные ногти могут указывать на анемию, а желтые могут быть связаны с проблемами печени. Кроме того, ногти могут менять цвет из-за курения или употребления краски для ногтей.',
                  'Скорость роста ногтей не всегда одинакова. Летом, в сезон открытой обуви они растут быстрее, а зимой медленнее.',
                  'Ломкость ногтей может быть вызвана несколькими факторами. Вот некоторые из них:\n\n<b>Недостаток влаги:</b> Сухие ногти более склонны к ломкости. Убедитесь, что вы увлажняете ногти и кожу вокруг них, используя специальные кремы или масла для ногтей.\n\n'
                  '<b>Недостаток питательных веществ:</b> Недостаток важных питательных веществ, таких как биотин (витамин B7), цинк и железо, может привести к хрупкости ногтей. Включите в свой рацион продукты, богатые этими веществами, например, яйца, орехи, овсянку и рыбу.\n\n'
                  '<b>Частое воздействие воды:</b> Частое мытье рук и длительное пребывание в воде (например, при мытье посуды) может ослабить ногти и сделать их более ломкими. Постарайтесь использовать резиновые перчатки, чтобы защитить ногти от воздействия воды\n\n.'
                  '<b>Использование агрессивных химических средств:</b> Контакт с агрессивными химическими веществами, такими как отбеливатели, растворители и моющие средства, может повредить ногти и сделать их хрупкими. Носите перчатки при работе с такими веществами.\n\n'
                  '<b>Механические повреждения:</b> Частое использование ногтей для открывания упаковок, скребка или других механических действий может привести к ломкости. Постарайтесь быть более осторожными.',
                  'Вредная привычка грызть ногти однажды принесла пользу. Чтобы избавить от нее своих пациентов, стоматолог по имени Максвелл Лаппе в 1934 году придумал специальные пластинки, которые вскоре стали популярны как накладные ногти.',
                  'В 1920-30 годы широкое распространение получил лунный маникюр. Женщины опасались закрашивать ногти лаком полностью, считая, что полноценное покрытие не позволит им «дышать».']
    # await message.delete()
    mes_props = await message.answer(
        f'Идет редактирование. Пожалуйста, подождите...\n\n{facts_nail[random.randint(0, len(facts_nail)-1)]}')
    data = await state.get_data()
    photo_name = data['mode_ai'].get('photo_name')
    file_name = data['mode_ai'].get('file_name')
    idea = message.text
    # user_prop = await select_user(message.from_user.id)
    response_cargo, photo_url = await send_image_to_nails_ai(message.from_user.id, message.from_user.username, message.from_user.full_name,
                                 'user_prop.phone', file_name, photo_name, idea=idea, random_status=False)
    await bot.delete_message(message.from_user.id, mes_props.message_id)  # удаление сообщения о "идет редактирование..."
    builder = InlineKeyboardBuilder()
    builder.button(text=f'Случайный дизайн ❓', callback_data=f'ai_random')
    builder.button(text=f'ИИдея💡', callback_data=f'ai_idea')
    await message.answer_photo(photo_url, caption=f'{str(response_cargo)}\n\n', reply_markup=builder.as_markup())