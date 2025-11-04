from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup

MAIN_MENU = ReplyKeyboardMarkup(
    [['♈ Гороскоп', '🎲 Игра'], ['ℹ️ О боте']],
    resize_keyboard=True
)

ZODIAC_SIGNS = [
    '♈ Овен', '♉ Телец', '♊ Близнецы', '♋ Рак',
    '♌ Лев', '♍ Дева', '♎ Весы', '♏ Скорпион',
    '♐ Стрелец', '♑ Козерог', '♒ Водолей', '♓ Рыбы'
]

def horoscope_kb() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(sign, callback_data=f'horo_{sign.split()[1]}')]
        for sign in ZODIAC_SIGNS
    ]
    buttons.append([InlineKeyboardButton('🔙 Главное меню', callback_data='main_menu')])
    return InlineKeyboardMarkup(buttons)

def guess_kb(user_id: int) -> InlineKeyboardMarkup:
    """Inline-кнопки с цифрами 1-10 для игры."""
    buttons = [
        [InlineKeyboardButton(str(i), callback_data=f'guess_{i}_{user_id}')]
        for i in range(1, 11)
    ]
    buttons.append([InlineKeyboardButton('🔙 Главное меню', callback_data='main_menu')])
    return InlineKeyboardMarkup(buttons)