# - *- coding: utf- 8 - *-
from loader import dp, bot
from keyboards.user_keyboard import *
from data.sqlite import *
from states.user_states import *
from utils.links import *
from config.config_file import *
from utils.replacer import *

import os, time
from random import choice
from functions.check_subscribe import subscribed
from aiogram.utils.exceptions import BotBlocked
from functions.demotivator import Demotivator
from functions.text import BubbleDrawer, get_image_text
from functions.photo import create_sticker_from_picture

from aiogram import types
from aiogram.types import InputFile
from aiogram.types import ReplyKeyboardRemove
from aiogram.types.message import ContentType
from aiogram.dispatcher import FSMContext

import random


stats_text = f"""
👋🏻 <b>Добро пожаловать!</b>

🔝 <b>С помощью этого бота вы можете создать: мем, аватарку, шрифт или вотермарку</b>

<i>Выберите нужную вам кнопку:</i>
"""

async def user_adposted(user_id):
	if user_id not in config_file.global_admins:
		ids = await get_adpost_ids()
		for id in ids:
			id = id[0]
			user = await user_adposted_check(id, user_id)
			if user is False:
				data = await get_adpost(id)
				if data[1] != 'None':
					await bot.copy_message(user_id, data[2], data[3], parse_mode='Markdown', reply_markup=data[1], allow_sending_without_reply=True)
				else:
					await bot.copy_message(user_id, data[2], data[3], parse_mode='Markdown', allow_sending_without_reply=True)
				result = await add_adpost_seens(id, user_id)
				return None
	else:
		return


@dp.message_handler(commands=['start'], state="*", chat_type=[types.ChatType.PRIVATE])
async def start(message: types.message, state: FSMContext):
	await state.finish()	
	user = await get_user(message.from_user.id)
	uniq = 1
	if user is None:
		if ' ' in message.text:
			code = message.text.replace('/start ', '').strip()
			codes = await get_codes_adlinks()
			ref = code
			if (code, ) in codes:
				await add_count_adlink(code, message.from_user.id, time.time())
				uniq = 0
		
		await register_user(message.from_user.id, time.time(), uniq)
		
	if uniq == 0:
		await op_adlink._.set()
		await state.update_data(code=code)
		await message.answer(await dont_sub_message(), reply_markup=await sub(message.from_user.id))
	else:
		await message.answer(f"{stats_text}",reply_markup=await user_menu(message.from_user.id), disable_web_page_preview=True)


@dp.callback_query_handler(lambda c: 'remove_sticker_pack_' in c.data, state="*")
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	await state.finish()
	await c.message.delete()
	if await subscribed(c.from_user.id):
		data = c.data.replace('remove_sticker_pack_', '').split('|')
		await state.set_state('delete_sticker')
		await state.update_data(name=data[0])
		await bot.send_message(c.from_user.id, f'📝 <b>Подтвердите удаление набора стикеров <code>{data[0]}</code>:</b>', reply_markup=await delete_kb())
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: 'confirm' == c.data, state="*")
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	async with state.proxy() as data:
		name = data['name']
	await state.finish()
	await c.message.delete()
	if await subscribed(c.from_user.id):
		print(name, c.from_user.id)
		data = await get_sticker_pack(name, c.from_user.id)
		print(data)
		await delete_sticker_pack(data[2], c.from_user.id)
		await c.message.answer('✅<b> Успешно! </b>✅')
		await bot.send_message(c.from_user.id, '👇🏻 <i>Выберите, что хотите сделать с вашими стикерпаками:</i>', reply_markup=await sticker_packs_menu(c.from_user.id))
		await user_adposted(c.from_user.id)
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.message_handler(text='🗄 Созданные стикеры', state="*")
async def start(message: types.message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await bot.send_message(message.from_user.id, '👇🏻 <i>Выберите, что хотите сделать с вашими стикерпаками:</i>', reply_markup=await sticker_packs_menu(message.from_user.id))
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.callback_query_handler(lambda c: 'sticker_pack_' in c.data, state="*")
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	await state.finish()
	await c.message.delete()
	if await subscribed(c.from_user.id):
		data = c.data.replace('sticker_pack_', '').split('|')
		await bot.send_message(c.from_user.id, f'👇🏻 <i>Выберите, что хотите сделать с набором стикеров (<code>{data[0]}</code>):</i>', reply_markup=await sticker_pack_menu(data[0],c.from_user.id))
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: 'add_sticker_' in c.data, state="*")
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	await state.finish()
	await c.message.delete()
	if await subscribed(c.from_user.id):
		data = c.data.replace('add_sticker_', '').split('|')
		await add_sticker_state.emoji.set()
		await state.update_data(name=data[0])
		await bot.send_message(c.from_user.id, f'📝 <i>Отправьте эмоджи, описывающий ваш стикер:</i>')
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.message_handler(state=add_sticker_state.emoji)
async def start(message: types.message, state: FSMContext):
	async with state.proxy() as data:
		data['emoji'] = message.text[0]

	if await subscribed(message.from_user.id):
		await add_sticker_state.next()
		await bot.send_message(message.from_user.id, f'📝 <i>Перешлите стикер, полученный в этом боте:</i>')
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(state=add_sticker_state.sticker, content_types=[ContentType.STICKER])
async def start(message: types.message, state: FSMContext):
	async with state.proxy() as data:
		name = data['name']
		emoji = data['emoji']
		uuid = (await get_sticker_pack(name, message.from_user.id))[2]
	await state.finish()

	if await subscribed(message.from_user.id):
		data = await get_stickers_from_pack(name, message.from_user.id)
		print(uuid)
		sticker = message.sticker.file_id
		if data != None and data == 0:
			await bot.create_new_sticker_set(
							  user_id=message.from_user.id,
							  name=uuid,
							  title=f'{name} (via @{bot_user})',
							  png_sticker=sticker,
							  emojis=emoji)
		await bot.add_sticker_to_set(user_id=message.from_user.id, name=uuid, png_sticker=sticker, emojis=emoji)
		await add_sticker(name, message.from_user.id, uuid, sticker, emoji)
		await message.answer('✅<b> Успешно! </b>✅')
		await bot.send_message(message.from_user.id, f'👇🏻 <i>Выберите, что хотите сделать с набором стикеров (<code>{name}</code>):</i>', reply_markup=await sticker_pack_menu(name,message.from_user.id))
		await user_adposted(message.from_user.id)
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(text='🖼 Создать стикеры', state="*")
async def start(message: types.message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await bot.send_message(message.from_user.id, '👇🏻 <i>Выберите, что хотите создать:</i>', reply_markup=await stick_menu())
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.callback_query_handler(lambda c: 'create_' in c.data)
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	await c.message.delete()
	if await subscribed(c.from_user.id):
		text = 'Отправь фото с подписью' if c.data == 'create_dem' else 'Отправь фото' if c.data == 'create_photo' else 'Выбери, как будет выглядеть твой стикер' if c.data == 'create_text' else 'Пожалуйста, введите название набора стикеров'
		kb = await text_menu() if c.data == 'create_text' else await cancel_kb()
		if c.data == 'create_text':
			await global_state.text.set()
		else:
			await global_state.thing.set()
		await state.update_data(what=c.data.replace('create_', ''))
		await bot.send_message(c.from_user.id, f'📝 <i>{text}</i>', reply_markup = kb)
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: 'text_' in c.data, state=global_state.text)
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	async with state.proxy() as data:
		data['text'] = c.data.replace('text_','',1)

	await c.message.delete()
	if await subscribed(c.from_user.id):
		if 'photo' in c.data:
			await state.finish()
			await global_state.thing.set()
			await state.update_data(what='text_photo')
			await bot.send_message(c.from_user.id, '📝 <i>Отправь текст:</i>')
		else:
			await global_state.next()
			await bot.send_message(c.from_user.id, '📝 <i>Выбери цвет текста:</i>', reply_markup = await color_menu())
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: 'color_' in c.data, state=global_state.color)
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	colors = {
		'⬜️': [(255, 255, 255), (200, 200, 200)],
		'⬛️': [(0, 0, 0), (50, 50, 50)],
		'🟦': [(0, 0, 255), (0, 0, 200)],
		'🟩': [(0, 255, 0), (0, 200, 0)],
		'🟨': [(255, 194, 0), (255, 170, 0)],
		'🟥': [(255, 0, 0), (200, 0, 0)]
	}
	async with state.proxy() as data:
		data['color'] = colors[c.data.replace('color_', '')]

	await c.message.delete()
	if await subscribed(c.from_user.id):
		await global_state.next()
		await bot.send_message(c.from_user.id, '📝 <i>Отправь текст:</i>')
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.message_handler(state=global_state.thing, content_types=[ContentType.PHOTO, ContentType.TEXT])
async def global_state_st(message: types.message, state: FSMContext):
	async with state.proxy() as data:
		what = data['what']
		try:
			color = data['color']
		except:
			pass
	await state.finish()

	if await subscribed(message.from_user.id):
		if what == 'sticker_pack':
			if len(await get_sticker_packs(message.from_user.id)) <= 12:
				name = message.text
				await add_sticker_pack(name, message.from_user.id, await random_word(8)+'_by_'+bot_user)
				await message.answer('👇🏻 <i>Выберите, что хотите сделать с вашими стикерпаками:</i>', reply_markup=await sticker_packs_menu(message.from_user.id))
			else:
				await message.answer('⛔️ <b>Вы пытаетесь превысить доступное количество стикерпаков (<code>12</code>)</b> ⛔️')

		elif what == 'dem':
			src_rand = f'data/temp/{message.from_user.id}.jpg'
			res_rand = f'data/temp/demotivator_{message.from_user.id}.jpg'
			await message.photo[-1].download(destination_file=src_rand)

			data = []
			try:
				data.append(message.caption.split('\n')[0])
				data.append(message.caption.split('\n')[1])
			except:
				data = [message.caption]

			dem = Demotivator(*data) # 2 строчки
			dem.create(src_rand, result_filename=res_rand, watermark=bot_user, delete_file=True, arrange=True) # Название изображения, которое будет взято за основу демотиватора

			await bot.send_photo(message.from_user.id, photo=InputFile(res_rand), caption=f'<b>Сделано с помощью: @{bot_user}</b>')
			await user_adposted(message.from_user.id)
			os.remove(res_rand)

		elif what == 'photo':
			res_rand = f'data/temp/sticker_{message.from_user.id}.png'
			await message.photo[-1].download(destination_file=res_rand)
			await bot.send_sticker(message.from_user.id, InputFile(await create_sticker_from_picture(res_rand)))
			os.remove(res_rand)
			await user_adposted(message.from_user.id)

		elif what == 'text':
			res_rand = f"data/temp/text_{message.from_user.id}.png"
			await bot.send_sticker(message.from_user.id, InputFile(await get_image_text(res_rand, color, message.text)))
			await user_adposted(message.from_user.id)

		elif what == 'text_photo':
			sticker_set_name = f"data/temp/quote_{message.from_user.id}.png"
			profile_photo = f"data/temp/profile_{message.from_user.id}.jpg"

			b = BubbleDrawer(message)

			result = await bot.get_user_profile_photos(message.from_user.id,limit=1)
			if result.total_count > 0:
				file = await bot.get_file(result.photos[0][0].file_id)
				await file.download(destination_file=profile_photo)
				b.set_avatar(profile_photo)

			b.draw()
			b.save(sticker_set_name)
			await bot.send_sticker(message.from_user.id, InputFile(sticker_set_name))
			os.remove(profile_photo)
			os.remove(sticker_set_name)
			await user_adposted(message.from_user.id)
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(text = '✨ Темы', state="*")
async def themes(message: types.Message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await message.answer_video(video='https://telegra.ph/file/f777ff5d85268ad563481.mp4', caption='https://t.me/addtheme/RSoes7B9qhsF1c2O', reply_markup=await theme_btns())
		await user_adposted(message.from_user.id)
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(text = '✍️ Языки', state="*")
async def languages(message: types.Message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await message.answer_video(video='https://telegra.ph/file/212f932f2ecec2f8888e0.mp4', caption='https://t.me/setlanguage/warcats', reply_markup=await lang_btns())
		await user_adposted(message.from_user.id)
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(text = '🎃 Эмодзи', state="*")
async def emojis(message: types.Message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await message.answer_video(video='https://telegra.ph/file/e01d5bb17611fdb413ee1.mp4', caption='https://t.me/addemoji/memcat2', reply_markup=await emoji_btns())
		await user_adposted(message.from_user.id)
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(text = '🔝 Шрифты', state="*")
async def fonts(message: types.Message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await FontState.first.set()
		await bot.send_message(message.from_user.id, '<b>💬 Отправьте Ваш текст:</b>', reply_markup=await font_back())
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(text = '🌟 Стикеры', state="*")
async def stickers(message: types.Message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await bot.send_message(message.from_user.id, '👇 Выберите кнопку ниже:', reply_markup=await sticker_menu())
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.message_handler(state = FontState.first)
async def fonts_result(message: types.Message, state: FSMContext):
	if await subscribed(message.from_user.id):
		if message.text == '🏠 Главное меню':
			await state.finish()
			await message.answer(f"{stats_text}", reply_markup=await user_menu(message.from_user.id),
								disable_web_page_preview=True)
		else:
			switch_keyboard = types.InlineKeyboardMarkup()
			switch_keyboard.add(
				types.InlineKeyboardButton(
					text="Посмотреть шрифты",
					switch_inline_query_current_chat=f"{message.text}",
				))
			await message.answer("<i>Ваш текст конвертирован пожалуйста выберите шрифт:</i>",
								reply_markup=switch_keyboard,
								parse_mode="HTML")
			await user_adposted(message.from_user.id)
	else:
		await state.finish()
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.inline_handler(state = '*')
async def font_inline(query: types.InlineQuery):
	try:
		msg = await generate_texts(query.query)
		await bot.answer_inline_query(query.id, results=msg)
	except Exception as e:
		print(e)


@dp.callback_query_handler(lambda c: c.data == 'theme_android')
async def theme_android_random(c: types.CallbackQuery):
	if await subscribed(c.from_user.id):
		try:
			rand = random.choice(android_theme)
			await c.message.edit_caption(caption=rand, reply_markup=await theme_btns())
		except:
			rand = random.choice(android_theme)
			await c.message.edit_caption(caption=rand, reply_markup=await theme_btns())
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: c.data == 'theme_ios')
async def theme_ios_random(c: types.CallbackQuery):
	if await subscribed(c.from_user.id):
		try:
			rand = random.choice(ios_theme)
			await c.message.edit_caption(caption=rand, reply_markup=await theme_btns())
		except:
			rand = random.choice(ios_theme)
			await c.message.edit_caption(caption=rand, reply_markup=await theme_btns())
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: c.data == 'theme_desktop')
async def theme_desktop_random(c: types.CallbackQuery):
	if await subscribed(c.from_user.id):
		try:
			rand = random.choice(desktop_theme)
			await c.message.edit_caption(caption=rand, reply_markup=await theme_btns())
		except:
			rand = random.choice(desktop_theme)
			await c.message.edit_caption(caption=rand, reply_markup=await theme_btns())
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: c.data == 'lang_more')
async def lang_random(c: types.CallbackQuery):
	if await subscribed(c.from_user.id):
		try:
			rand = random.choice(lang_list)
			await c.message.edit_caption(caption=rand, reply_markup=await lang_btns())
		except:
			rand = random.choice(lang_list)
			await c.message.edit_caption(caption=rand, reply_markup=await lang_btns())
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: c.data == 'emoji_more')
async def emoji_random(c: types.CallbackQuery):
	if await subscribed(c.from_user.id):
		try:
			rand = random.choice(emoji_list)
			await c.message.edit_caption(caption=rand, reply_markup=await emoji_btns())
		except:
			rand = random.choice(emoji_list)
			await c.message.edit_caption(caption=rand, reply_markup=await emoji_btns())
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: c.data == 'check_sub', state = op_adlink._)
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	await c.message.delete()
	if await subscribed(c.from_user.id):
		async with state.proxy() as data:
			code = data['code']
		await add_count_adlink_op(code)
		await bot.send_message(c.from_user.id, stats_text, reply_markup = await user_menu(c.from_user.id), disable_web_page_preview=True)
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: c.data == 'check_sub', state = '*')
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	await state.finish()
	user = await get_user(c.from_user.id)
	if user is None:
		await register_user(c.from_user.id, time.time())

	if await subscribed(c.from_user.id):
		await c.message.delete()
		await bot.send_message(c.from_user.id, stats_text, reply_markup = await user_menu(c.from_user.id), disable_web_page_preview=True)
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.callback_query_handler(lambda c: c.data == 'menu', state = '*')
async def check_sub_handler(c: types.CallbackQuery, state: FSMContext):
	await state.finish()
	if await subscribed(c.from_user.id):
		await c.message.delete()
		await c.message.answer(f"{stats_text}",reply_markup=await user_menu(c.from_user.id), disable_web_page_preview=True)
	else:
		await bot.send_message(c.from_user.id, await dont_sub_message(), reply_markup=await sub(c.from_user.id))


@dp.message_handler(text = "/chat_id", state = "*")
async def chat_id(message: types.Message, state: FSMContext):
	await message.answer(f'❄️ <b>Chat ID is:</b> <code>{message.chat.id}</code>')


@dp.message_handler(text = '🏠 Главное меню', state = '*')
async def back_to_main(message: types.Message, state: FSMContext):
	await state.finish()
	if await subscribed(message.from_user.id):
		await message.answer(f"{stats_text}",reply_markup=await user_menu(message.from_user.id), disable_web_page_preview=True)
	else:
		await bot.send_message(message.from_user.id, await dont_sub_message(), reply_markup=await sub(message.from_user.id))


@dp.chat_join_request_handler()
async def echo(message: types.Message):
	try:
		await bot.approve_chat_join_request(message.chat.id, message.from_user.id)
		user = await get_user(message.from_user.id)
		if user is None:
			await register_user(message.from_user.id, time.time())
		try:
			await bot.send_message(message.from_user.id, stats_text, reply_markup=await inline_menu(), disable_web_page_preview=True)
		except Exception as e:
			#print(e)
			pass
	except:
		pass
