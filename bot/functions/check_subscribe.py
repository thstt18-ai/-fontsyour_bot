cat > /opt/bot/functions/check_subscribe.py <<'EOF'
from loader import dp, bot
from data.sqlite import *

from aiogram import types
from aiogram.types import ReplyKeyboardRemove
from aiogram.dispatcher import FSMContext


async def sub_channel(link, user_id):
    try:
        data = await bot.get_chat_member(chat_id=link[1], user_id=user_id)
    except Exception:
        return True

    return str(data.status) != 'left'


async def subscribed(user_id):
    ids = await get_links()
    if not ids:               # защита от None / пустого списка
        return True

    check = []
    for data in ids:
        if data[2] == 'channel':
            try:
                member = await bot.get_chat_member(chat_id=data[1], user_id=user_id)
                check.append(str(member.status) != 'left')
            except Exception:
                check.append(True)

    return False not in check
EOF