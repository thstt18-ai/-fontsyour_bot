from telegram import Update
from telegram.ext import ContextTypes
from keyboards import horoscope_kb
from services.horo_parser import get_horoscope

async def horo_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        'Выбери знак зодиака:', reply_markup=horoscope_kb()
    )

async def horo_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    sign = query.data.split('_')[1]          # horo_oven -> oven
    text = await get_horoscope(sign)
    await query.edit_message_text(text, reply_markup=horoscope_kb())