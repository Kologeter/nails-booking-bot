from aiogram import types, Bot


async def set_default_commands(yo: Bot):
    commands =[
            types.BotCommand(command='start', description='Перезапустить бота'),
            types.BotCommand(command='heeeeeelp', description='Помощь'),
            types.BotCommand(command='price', description='Прайс'),
            types.BotCommand(command='portfolio', description='Портфолио'),
            types.BotCommand(command='office', description='Адрес'),
            types.BotCommand(command='contact', description='Связь с мастером Анастасией')
        # types.MenuButton(web_app='')
        ]
    await yo.set_my_commands(commands, types.BotCommandScopeDefault())