import random
from telegram import Update
from telegram.ext import ContextTypes
from keyboards import guess_kb, MAIN_MENU

async def game_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    number = random.randint(1, 10)
    context.user_data['game_number'] = number
    context.user_data['game_tries'] = 5
    await update.message.reply_text(
        'Я загадал число от 1 до 10. Угадай за 5 попыток!',
        reply_markup=guess_kb(user.id)
    )

async def game_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data.split('_')        # guess_3_123456
    guess, user_id = int(data[1]), int(data[2])
    if user_id != query.from_user.id:
        await query.answer('Эта кнопка не для тебя!', show_alert=True)
        return

    number = context.user_data['game_number']
    tries = context.user_data['game_tries'] - 1
    context.user_data['game_tries'] = tries

    if guess == number:
        await query.edit_message_text(
            '🎉 Угадал! Молодец. Хочешь ещё?', reply_markup=guess_kb(user_id)
        )
        context.user_data.pop('game_number', None)
    elif tries == 0:
        await query.edit_message_text(
            f'😢 Попытки закончились. Было число {number}.',
            reply_markup=guess_kb(user_id)
        )
        context.user_data.pop('game_number', None)
    else:
        hint = 'Больше' if guess < number else 'Меньше'
        await query.edit_message_text(
            f'{hint}. Осталось попыток: {tries}',
            reply_markup=guess_kb(user_id)
        )