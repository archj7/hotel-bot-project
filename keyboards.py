from telegram import ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup

def get_main_keyboard():
    keyboard = [
        ['📋 Список номеров', '🔍 Поиск номера'],
        ['💼 Забронировать', '❌ Мои брони'],
        ['📊 Статистика', 'ℹ️ Помощь']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_admin_keyboard():
    """Клавиатура администратора"""
    keyboard = [
        ['👑 Админ панель'],
        ['📋 Все брони', '🚫 Отменить любую бронь'],
        ['👥 Все пользователи', '📊 Полная статистика'],
        ['↩️ В главное меню']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_room_types_keyboard():
    keyboard = [
        ['Standard', 'Luxury'],
        ['Suite', 'Economy', 'Family'],
        ['Business', 'All Types'],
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

def create_admin_bookings_keyboard(bookings):
    """Клавиатура со всеми бронями для админа"""
    keyboard = []
    for booking in bookings:
        if booking.status == 'active':
            keyboard.append([InlineKeyboardButton(
                f"Бронь #{booking.id}: {booking.user.first_name} - Номер {booking.room.room_number}",
                callback_data=f"admin_cancel_{booking.id}"
            )])
    keyboard.append([InlineKeyboardButton("↩️ Назад", callback_data="admin_back")])
    return InlineKeyboardMarkup(keyboard)