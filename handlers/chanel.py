import asyncio
import os

import aiohttp
from dotenv import load_dotenv
from data import config
from loader import logger

from utils.db_api.schemas.user import awaiting_users

load_dotenv()

async def send_telegram(text: str):
    if config.logs is True:
        token = str(os.getenv('BOT_TOKEN'))
        url = "https://api.telegram.org/bot"
        channel_id = os.getenv('LOGS_CHANNEL_ID', '')
        url += token
        method = url + "/sendMessage"

        data_send ={"chat_id": channel_id,
                    "text": text
                    }

        async with aiohttp.ClientSession() as session:
            async with session.post(method, data=data_send) as r_post:
                # r = r_post.post(method, data={
                #      "chat_id": channel_id,
                #      "text": text
                #       })
                logger.debug(f'{await r_post.text()}')
                if r_post.status != 200:
                    raise Exception("post_text error")

# asyncio.run(send_telegram('Тест 1'))