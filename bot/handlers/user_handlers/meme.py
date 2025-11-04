import os

from aiogram import types, Dispatcher
from aiogram.dispatcher import FSMContext
from PIL import Image, ImageDraw, ImageFont
from aiogram.types import InputFile
from config.config_file import *

from loader import *


@dp.message_handler(commands=['m'], state = '*', chat_type=[types.ChatType.SUPERGROUP, types.ChatType.GROUP])
async def main(message: types.Message, state: FSMContext):
    await state.finish()
    if message.reply_to_message:
        text = message.reply_to_message.text
        if len(text) >= 60:
            return await message.reply(f'Для использования функции демотиватора попросите администрацию добавить бота в админы, шрифты тут: @{bot_user} ')

        await do_demotivator(message, text)

    elif ' ' in message.text:
        text = message.text.replace('/m ', '')
        await do_demotivator(message, text)

    else:
        await message.answer_photo('https://telegra.ph/file/72c1e4e9b722da0f30054.jpg', f'Попробуй команду /m в ответе на сообщение или же для использования функции демотиватора попросите администрацию добавь бот в админы, шрифты тут: @{bot_user} ')


async def do_demotivator(message: types.Message, text: str):
    path = os.getcwd()
    image = Image.open(f'socrate.jpg')
    font = ImageFont.truetype("comicz.ttf", size=35)
    if len(text) >= 24:
        text = split_text(text)
        for i, t in enumerate(text):
            text_width, text_height = font.getsize(t)
            background = Image.new("RGB", (text_width, text_height - 12), "black")

            draw_background = ImageDraw.Draw(background)
            draw_background.text((0, -12), t, fill=(34, 215, 235), font=font)

            image.paste(background, (35, 300 + (i * 38)))
        image.save(f'files/{message.from_user.id}.webp')
        await message.answer_sticker(InputFile(f'files/{message.from_user.id}.webp'))

    else:

        text_width, text_height = font.getsize(text)
        background = Image.new("RGB", (text_width, text_height - 12), "black")

        draw_background = ImageDraw.Draw(background)

        draw_background.text((0, -12), text, fill=(34, 215, 235), font=font)

        image.paste(background, (50, 350))
        image.save(f'files/{message.from_user.id}.webp')
        await message.answer_sticker(InputFile(f'files/{message.from_user.id}.webp'))
        os.remove(f'files/{message.from_user.id}.webp')


def split_text(text):
    words = text.split()
    result = []
    current_item = ""

    for word in words:
        current_item += word + " "

        if len(current_item.split()) >= 3:
            result.append(current_item.strip())
            current_item = ""

    if current_item.strip():
        result.append(current_item.strip())

    return result