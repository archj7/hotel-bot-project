from telegram import ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup

def get_main_keyboard():
    keyboard = [
        ['📋 Список номеров', '🔍 Поиск номера'],
        ['💼 Забронировать', '❌ Мои брони'],
        ['📊 Статистика', 'ℹ️ Помощь']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_room_types_keyboard():
    keyboard = [
        ['Standard', 'Luxury'],
        ['Suite', 'All Types'],
        ['↩️ Назад']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def create_rooms_keyboard(rooms):
    keyboard = []
    for room in rooms:
        keyboard.append([InlineKeyboardButton(
            f"Номер {room.room_number} - {room.room_type} ({room.price_per_night} руб/ночь)",
            callback_data=f"room_{room.room_number}"
        )])
    return InlineKeyboardMarkup(keyboard)

def create_cancel_keyboard(rooms):
    """Клавиатура для отмены брони"""
    keyboard = []
    for room in rooms:
        keyboard.append([InlineKeyboardButton(
            f"❌ Номер {room.room_number} - {room.room_type}",
            callback_data=f"cancel_{room.room_number}"
        )])
    keyboard.append([InlineKeyboardButton("↩️ Назад", callback_data="cancel_back")])
    return InlineKeyboardMarkup(keyboard)