import builtins
import typing
from datetime import datetime

from aiogram import BaseMiddleware, types
from aiogram.filters.callback_data import CallbackData
from aiogram.dispatcher.flags import get_flag
from aiogram.utils.chat_action import ChatActionSender
from pydantic import BaseModel

from loader import bot, logger

from aiogram.filters import Filter
import aiogram


class BooksCallback(CallbackData, prefix='user'):
    place: str
    service_type: str
    day: str
    month_name: str
    time: str

class FreePlace(BaseModel):
    id: int
    available_from: datetime  # При сериализации в JSON будет в ISO 8601

class OptionalFilter(CallbackData, prefix='optional'):
    trigger: str
    day: str
    month: str
    weekday: str
    time: str

# class Choosing_month_filter(CallbackData, prefix='m_c'):
#     name: str
#     back: str

class Choose_which_month_transfer(CallbackData, prefix='which_month_transfer'):
    action: str
    day: str
    back: str

class Confirmation(CallbackData, prefix='which_month'):
    '''
    Момент выбора даты со временем
    date_with_time: строка datetime формата '%d %B
    '''
    date_with_time: str
    back: str

class Cst(CallbackData, prefix='Choose_service_type'):
    name: str
    price: int
    manual: bool

    action: str

class Choose_service_type_manual(CallbackData, prefix='Choose_service_type_manual'):
    name: str
    price: int


class TransferChooseType(CallbackData, prefix='Transfer_choose_type'):
    name: str
    price: int

class AdminRecordUser(CallbackData, prefix='AdminRecordUser_'):
    user_id: int

class Blacklist_record(CallbackData, prefix='blacklist_record'):
    user_id: int
    action: str

class ChatActionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: typing.Callable[[types.Message, typing.Dict[str, typing.Any]], typing.Awaitable[typing.Any]],
        event: types.Message,
        data: typing.Dict[str, typing.Any]
    ) -> typing.Any:
        long_operation_type = get_flag(data, "long_operation")

        # Если такого флага на хэндлере нет
        if not long_operation_type:
            logger.debug('if not long_operation_type')
            return await handler(event, data)

        # Если флаг есть
        async with ChatActionSender(
                action=long_operation_type,
                chat_id=event.from_user.id,
                bot=bot
        ):
            return await handler(event, data)

# class CallbackActionMiddleware(ActionMiddleware):

class List_changer: #смена страниц
    def __init__(self):
        self.count = []
        self.usernames = []
        self.names = []
        self.phones = []

    def update_count(self, new_count: list):
        logger.debug(f'new_count {new_count}')
        self.count.append(int(new_count))

    def update_usernames(self, new_usernames: list):
        self.usernames.append(new_usernames)

    def update_names(self, new_names: list):
        self.names.append(new_names)

    def update_phones(self, new_phones: list):
        self.phones.append(new_phones)

    def get_all_list_changer(self):
        count_send = list(self.count)
        usernames_send = list(self.usernames)
        names_send = list(self.names)
        phones_send = list(self.phones)
        return count_send, usernames_send, names_send, phones_send

# class StorageMessageData:
#     def __init__(self):
#         self.message_id_autobook = []
#
#     def update_message_id(self, new_messages_id: list):
#         # logger.debug(f'')
#         self.message_id_autobook.append(new_messages_id)
#
#     def
#
#     def get_all_list_storage(self):
#         messages_id = list(self.message_id_autobook)
#         return messages_id