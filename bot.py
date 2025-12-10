import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    CallbackQueryHandler, ContextTypes, filters
)

from database import DatabaseManager
from keyboards import get_main_keyboard, get_admin_keyboard, get_room_types_keyboard, create_rooms_keyboard, create_cancel_keyboard, create_admin_bookings_keyboard
from config import BOT_TOKEN
from models import HotelRoom

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

print("=" * 50)
print("🚀 HOTEL BOT - СИСТЕМА БРОНИРОВАНИЯ НОМЕРОВ")
print("=" * 50)

class HotelBot:
    def __init__(self):
        print("🔧 Инициализация системы...")
        self.db = DatabaseManager()
        self.db.add_sample_data()
        print("✅ База данных инициализирована")
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        print(f"👤 Пользователь {user.first_name} (@{user.username}) запустил бота")
        
        # Регистрируем/получаем пользователя
        db_user = self.db.get_or_create_user(
            telegram_id=user.id,
            first_name=user.first_name,
            username=user.username
        )
        
        if db_user.is_admin:
            await update.message.reply_text(
                "👑 **Панель администратора**\n"
                "Выберите действие из меню ниже:",
                reply_markup=get_admin_keyboard()
            )
        else:
            await update.message.reply_text(
                "🏨 **Добро пожаловать в систему бронирования гостиницы!**\n\n"
                "Здесь вы можете:\n"
                "• Просмотреть доступные номера\n"
                "• Забронировать понравившийся номер\n"
                "• Управлять своими бронированиями\n"
                "• Получить статистику гостиницы\n\n"
                "Выберите действие из меню ниже:",
                reply_markup=get_main_keyboard()
            )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = """
        📖 **СПРАВОЧНАЯ ИНФОРМАЦИЯ**

        **Основные функции:**
        📋 Список номеров - показать все доступные номера
        🔍 Поиск номера - поиск по типу номера
        💼 Забронировать - забронировать конкретный номер
        ❌ Мои брони - посмотреть и отменить свои брони
        📊 Статистика - информация о номерах

        **Для администраторов:**
        👑 Админ панель - управление всеми бронями
        📋 Все брони - просмотр всех бронирований
        🚫 Отменить любую бронь - отмена любой брони
        📊 Полная статистика - детальная статистика

        **Команды:**
        /start - начать работу
        /help - показать эту справку
        /admin - панель администратора (только для админов)
        /makeadmin - стать администратором
        """
        await update.message.reply_text(help_text)
    
    async def make_me_admin(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда для назначения админа"""
        user = update.effective_user
        print(f"🛠️ Запрос на админку от {user.first_name} (ID: {user.id})")
        
        # ЗАМЕНИ ЭТОТ ID НА СВОЙ TELEGRAM ID!
        ADMIN_ID = 1193060523  # ← ЗАМЕНИ НА СВОЙ ID! Узнать через @userinfobot
        
        if user.id == ADMIN_ID:
            success = self.db.make_user_admin(user.id)
            if success:
                await update.message.reply_text(
                    "👑 **Вы назначены администратором!**\n\n"
                    "Теперь вам доступны:\n"
                    "• Просмотр всех бронирований\n"
                    "• Отмена любых броней\n"
                    "• Полная статистика\n"
                    "• Управление пользователями\n\n"
                    "Используйте /admin для доступа к панели.",
                    reply_markup=get_admin_keyboard()
                )
                print(f"✅ Пользователь {user.first_name} назначен администратором")
            else:
                await update.message.reply_text("❌ Ошибка при назначении администратора.")
        else:
            await update.message.reply_text("❌ У вас нет прав для этой команды.")
    
    async def admin_panel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Панель администратора"""
        user = update.effective_user
        db_user = self.db.get_or_create_user(user.id, user.first_name, user.username)
        
        if db_user.is_admin:
            await update.message.reply_text(
                "👑 **ПАНЕЛЬ АДМИНИСТРАТОРА**\n\n"
                "**Доступные действия:**\n"
                "📋 Все брони - просмотр всех активных броней\n"
                "🚫 Отменить любую бронь - отмена любой брони\n"
                "👥 Все пользователи - список пользователей\n"
                "📊 Полная статистика - детальная статистика\n"
                "↩️ В главное меню - возврат в обычный режим\n\n"
                "Выберите действие:",
                reply_markup=get_admin_keyboard()
            )
        else:
            await update.message.reply_text("❌ У вас нет прав администратора.")
    
    async def show_rooms(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать все доступные номера"""
        rooms = self.db.get_available_rooms()
        
        if not rooms:
            await update.message.reply_text("❌ На данный момент нет доступных номеров.")
            return
        
        message = "🏨 **ДОСТУПНЫЕ НОМЕРА**\n\n"
        for room in rooms:
            # Парсим удобства из JSON строки
            amenities = eval(room.amenities) if room.amenities else []
            amenities_str = ", ".join(amenities) if amenities else "стандартные"
            
            message += (
                f"🔹 **НОМЕР {room.room_number}**\n"
                f"   🏷️ Тип: {room.room_type}\n"
                f"   💰 Цена: {room.price_per_night} руб./ночь\n"
                f"   👥 Вместимость: до {room.capacity} чел.\n"
                f"   🏢 Этаж: {room.floor}\n"
                f"   🌅 Вид: {room.view_type}\n"
                f"   🛋️ Удобства: {amenities_str}\n"
                f"   📝 {room.description}\n\n"
            )
        
        message += "💼 Для бронирования выберите 'Забронировать' в меню"
        await update.message.reply_text(message)
    
    async def search_rooms(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Поиск номеров по типу"""
        await update.message.reply_text(
            "🔍 **ПОИСК НОМЕРА ПО ТИПУ**\n\n"
            "Выберите тип номера для поиска:",
            reply_markup=get_room_types_keyboard()
        )
    
    async def handle_room_type(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка выбора типа номера"""
        room_type = update.message.text
        
        if room_type == "↩️ Назад":
            await update.message.reply_text(
                "Главное меню:",
                reply_markup=get_main_keyboard()
            )
            return
        
        if room_type == "All Types":
            rooms = self.db.get_available_rooms()
            room_type_text = "все типы"
        else:
            rooms = self.db.get_rooms_by_type(room_type)
            room_type_text = room_type.lower()
        
        if not rooms:
            await update.message.reply_text(f"❌ Нет доступных номеров типа '{room_type}'.")
            return
        
        message = f"🏨 **НАЙДЕННЫЕ НОМЕРА ({room_type_text}):**\n\n"
        for room in rooms:
            message += (
                f"🔹 **Номер {room.room_number}**\n"
                f"   💰 {room.price_per_night} руб./ночь\n"
                f"   👥 До {room.capacity} чел.\n"
                f"   📝 {room.description}\n\n"
            )
        
        await update.message.reply_text(message)
    
    async def book_room_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начало процесса бронирования"""
        rooms = self.db.get_available_rooms()
        
        if not rooms:
            await update.message.reply_text("❌ Извините, все номера заняты.")
            return
        
        await update.message.reply_text(
            "💼 **ВЫБОР НОМЕРА ДЛЯ БРОНИРОВАНИЯ**\n\n"
            "Выберите номер из списка ниже:",
            reply_markup=create_rooms_keyboard(rooms)
        )
    
    async def handle_room_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка выбора номера для брони"""
        query = update.callback_query
        await query.answer()
        
        room_number = query.data.replace("room_", "")
        room = self.db.get_room_by_number(room_number)
        user = query.from_user
        
        if room and room.is_available:
            # Создаем бронирование
            booking = self.db.create_booking(room_number, user.id)
            if booking:
                await query.edit_message_text(
                    f"✅ **БРОНИРОВАНИЕ ПОДТВЕРЖДЕНО!**\n\n"
                    f"**Детали брони:**\n"
                    f"🏨 Номер: {room.room_number}\n"
                    f"🏷️ Тип: {room.room_type}\n"
                    f"💰 Цена за ночь: {room.price_per_night} руб.\n"
                    f"👤 Забронировано: {user.first_name}\n"
                    f"📅 Заезд: {booking.check_in_date.strftime('%d.%m.%Y')}\n"
                    f"📅 Выезд: {booking.check_out_date.strftime('%d.%m.%Y')}\n"
                    f"💵 Итого: {booking.total_price} руб.\n\n"
                    f"Для отмены брони используйте 'Мои брони' в меню."
                )
                print(f"✅ Бронь создана: {user.first_name} → номер {room.room_number}")
            else:
                await query.edit_message_text("❌ Ошибка при создании бронирования.")
        else:
            await query.edit_message_text("❌ Этот номер уже забронирован или не существует.")
    
    async def show_statistics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать статистику для обычных пользователей"""
        rooms = self.db.session.query(HotelRoom).all()
        available_rooms = [r for r in rooms if r.is_available]
        booked_rooms = [r for r in rooms if not r.is_available]
        
        stats_text = (
            "📊 **СТАТИСТИКА ГОСТИНИЦЫ**\n\n"
            f"🏨 Всего номеров: {len(rooms)}\n"
            f"✅ Свободных: {len(available_rooms)}\n"
            f"❌ Забронировано: {len(booked_rooms)}\n\n"
            f"💰 Средняя цена: {sum(r.price_per_night for r in rooms) / len(rooms):.2f} руб.\n\n"
            f"📈 Загрузка: {(len(booked_rooms) / len(rooms) * 100):.1f}%"
        )
        
        await update.message.reply_text(stats_text)
    
    async def cancel_booking_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать брони пользователя для отмены"""
        user = update.effective_user
        bookings = self.db.get_user_bookings(user.id)
        
        if not bookings:
            await update.message.reply_text(
                "📭 У вас нет активных бронирований.\n"
                "Для бронирования номера выберите 'Забронировать' в меню."
            )
            return
        
        message = "🚫 **ВАШИ АКТИВНЫЕ БРОНИРОВАНИЯ**\n\n"
        for booking in bookings:
            message += (
                f"🔸 **Бронь #{booking.id}**\n"
                f"   🏨 Номер: {booking.room.room_number}\n"
                f"   🏷️ Тип: {booking.room.room_type}\n"
                f"   💰 Сумма: {booking.total_price} руб.\n"
                f"   📅 Период: {booking.check_in_date.strftime('%d.%m.%Y')} - {booking.check_out_date.strftime('%d.%m.%Y')}\n\n"
            )
        
        message += "Выберите номер для отмены брони:"
        
        # Создаем список комнат для клавиатуры
        rooms = [booking.room for booking in bookings]
        await update.message.reply_text(
            message,
            reply_markup=create_cancel_keyboard(rooms)
        )
    
    async def handle_cancel_booking(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка отмены брони пользователем"""
        query = update.callback_query
        await query.answer()
        user = query.from_user
        
        if query.data == "cancel_back":
            await query.edit_message_text(
                "Главное меню:",
                reply_markup=get_main_keyboard()
            )
            return
        
        room_number = query.data.replace("cancel_", "")
        success = self.db.cancel_booking(room_number, user.id)
        
        if success:
            await query.edit_message_text(
                f"✅ **БРОНИРОВАНИЕ ОТМЕНЕНО**\n\n"
                f"Бронь номера {room_number} успешно отменена.\n"
                f"Номер снова доступен для бронирования."
            )
            print(f"✅ Бронь отменена: {user.first_name} → номер {room_number}")
        else:
            await query.edit_message_text(
                "❌ **ОШИБКА ОТМЕНЫ**\n\n"
                "Не удалось отменить бронирование.\n"
                "Возможно, бронь уже отменена или не существует."
            )
    
    async def show_all_bookings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать все бронирования (для админа)"""
        user = update.effective_user
        db_user = self.db.get_or_create_user(user.id, user.first_name, user.username)
        
        if not db_user.is_admin:
            await update.message.reply_text("❌ У вас нет прав администратора.")
            return
        
        bookings = self.db.get_all_bookings()
        
        if not bookings:
            await update.message.reply_text("📭 Нет зарегистрированных бронирований.")
            return
        
        active_bookings = [b for b in bookings if b.status == 'active']
        cancelled_bookings = [b for b in bookings if b.status == 'cancelled']
        
        message = (
            "📋 **ВСЕ БРОНИРОВАНИЯ**\n\n"
            f"📊 Статистика:\n"
            f"   • Всего броней: {len(bookings)}\n"
            f"   • Активных: {len(active_bookings)}\n"
            f"   • Отмененных: {len(cancelled_bookings)}\n\n"
        )
        
        if active_bookings:
            message += "✅ **АКТИВНЫЕ БРОНИ:**\n"
            for booking in active_bookings[:10]:  # Показываем первые 10
                message += (
                    f"   #{booking.id}: {booking.user.first_name} → "
                    f"Номер {booking.room.room_number} "
                    f"({booking.total_price} руб.)\n"
                )
            
            if len(active_bookings) > 10:
                message += f"   ... и еще {len(active_bookings) - 10} броней\n"
        
        await update.message.reply_text(message)
    
    async def admin_cancel_booking_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начало отмены брони администратором"""
        user = update.effective_user
        db_user = self.db.get_or_create_user(user.id, user.first_name, user.username)
        
        if not db_user.is_admin:
            await update.message.reply_text("❌ У вас нет прав администратора.")
            return
        
        bookings = self.db.get_all_bookings()
        active_bookings = [b for b in bookings if b.status == 'active']
        
        if not active_bookings:
            await update.message.reply_text("📭 Нет активных бронирований для отмены.")
            return
        
        await update.message.reply_text(
            "🚫 **ОТМЕНА БРОНИ АДМИНИСТРАТОРОМ**\n\n"
            "Выберите бронь для отмены:",
            reply_markup=create_admin_bookings_keyboard(active_bookings)
        )
    
    async def handle_admin_cancel_booking(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка отмены брони администратором"""
        query = update.callback_query
        await query.answer()
        user = query.from_user
        
        db_user = self.db.get_or_create_user(user.id, user.first_name, user.username)
        if not db_user.is_admin:
            await query.edit_message_text("❌ У вас нет прав администратора.")
            return
        
        if query.data == "admin_back":
            await query.edit_message_text(
                "👑 Панель администратора:",
                reply_markup=get_admin_keyboard()
            )
            return
        
        booking_id = int(query.data.replace("admin_cancel_", ""))
        success = self.db.admin_cancel_booking(booking_id)
        
        if success:
            await query.edit_message_text(
                f"✅ **БРОНЬ #{booking_id} ОТМЕНЕНА АДМИНИСТРАТОРОМ**\n\n"
                f"Бронирование успешно отменено.\n"
                f"Номер освобожден для новых броней."
            )
            print(f"👑 Админ {user.first_name} отменил бронь #{booking_id}")
        else:
            await query.edit_message_text("❌ Ошибка при отмене брони.")
    
    async def show_full_statistics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Полная статистика для администратора"""
        user = update.effective_user
        db_user = self.db.get_or_create_user(user.id, user.first_name, user.username)
        
        if not db_user.is_admin:
            await update.message.reply_text("❌ У вас нет прав администратора.")
            return
        
        stats = self.db.get_statistics()
        
        stats_text = (
            "📊 **ПОЛНАЯ СТАТИСТИКА ГОСТИНИЦЫ**\n\n"
            f"🏨 **НОМЕРА:**\n"
            f"   • Всего номеров: {stats['total_rooms']}\n"
            f"   • Свободных: {stats['available_rooms']}\n"
            f"   • Забронированных: {stats['booked_rooms']}\n\n"
            
            f"👥 **ПОЛЬЗОВАТЕЛИ:**\n"
            f"   • Всего пользователей: {stats['total_users']}\n"
            f"   • Администраторов: {self.db.session.query(self.db.models.User).filter(self.db.models.User.is_admin == True).count()}\n\n"
            
            f"📋 **БРОНИРОВАНИЯ:**\n"
            f"   • Всего броней: {stats['total_bookings']}\n"
            f"   • Активных: {stats['active_bookings']}\n"
            f"   • Отмененных: {stats['cancelled_bookings']}\n\n"
            
            f"💰 **ФИНАНСЫ:**\n"
            f"   • Средняя цена за ночь: {stats['avg_price']:.2f} руб.\n"
            f"   • Общая стоимость активных броней: {sum(b.total_price for b in self.db.session.query(self.db.models.Booking).filter(self.db.models.Booking.status == 'active'))} руб.\n\n"
            
            f"🏆 **ПОПУЛЯРНОЕ:**\n"
            f"   • Самый популярный тип: {stats['popular_room_type']}\n"
            f"   • Количество броней этого типа: {stats['popular_room_count']}\n\n"
            
            f"📈 **ЗАГРУЗКА:** {(stats['booked_rooms'] / stats['total_rooms'] * 100):.1f}%"
        )
        
        await update.message.reply_text(stats_text)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        text = update.message.text
        
        # Определяем тип пользователя
        user = update.effective_user
        db_user = self.db.get_or_create_user(user.id, user.first_name, user.username)
        
        if db_user.is_admin:
            # Кнопки для администратора
            if text == '👑 Админ панель':
                await self.admin_panel(update, context)
            elif text == '📋 Все брони':
                await self.show_all_bookings(update, context)
            elif text == '🚫 Отменить любую бронь':
                await self.admin_cancel_booking_start(update, context)
            elif text == '👥 Все пользователи':
                await self.show_all_users(update, context)
            elif text == '📊 Полная статистика':
                await self.show_full_statistics(update, context)
            elif text == '↩️ В главное меню':
                await update.message.reply_text(
                    "Переключение в обычный режим...",
                    reply_markup=get_main_keyboard()
                )
            else:
                await update.message.reply_text(
                    "Используйте кнопки меню для навигации.",
                    reply_markup=get_admin_keyboard()
                )
        else:
            # Кнопки для обычного пользователя
            if text == '📋 Список номеров':
                await self.show_rooms(update, context)
            elif text == '🔍 Поиск номера':
                await self.search_rooms(update, context)
            elif text == '💼 Забронировать':
                await self.book_room_start(update, context)
            elif text == '❌ Мои брони':
                await self.cancel_booking_start(update, context)
            elif text == '📊 Статистика':
                await self.show_statistics(update, context)
            elif text == 'ℹ️ Помощь':
                await self.help_command(update, context)
            else:
                await update.message.reply_text(
                    "Используйте кнопки меню для навигации.\n"
                    "Или напишите /help для справки.",
                    reply_markup=get_main_keyboard()
                )

    async def show_all_users(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать всех пользователей (для админа)"""
        user = update.effective_user
        db_user = self.db.get_or_create_user(user.id, user.first_name, user.username)
        
        if not db_user.is_admin:
            await update.message.reply_text("❌ У вас нет прав администратора.")
            return
        
        users = self.db.get_all_users()
        
        if not users:
            await update.message.reply_text("👥 Нет зарегистрированных пользователей.")
            return
        
        message = "👥 **ВСЕ ПОЛЬЗОВАТЕЛИ**\n\n"
        for user in users[:20]:  # Показываем первые 20
            admin_badge = "👑 " if user.is_admin else ""
            message += (
                f"{admin_badge}**{user.first_name}**\n"
                f"   ID: {user.telegram_id}\n"
                f"   Username: @{user.username if user.username else 'нет'}\n"
                f"   Зарегистрирован: {user.created_at.strftime('%d.%m.%Y')}\n"
                f"   Броней: {len(user.bookings)}\n\n"
            )
        
        if len(users) > 20:
            message += f"... и еще {len(users) - 20} пользователей"
        
        await update.message.reply_text(message)

def main():
    """Основная функция запуска бота"""
    try:
        print("🔧 Создание экземпляра бота...")
        hotel_bot = HotelBot()
        
        print("🔧 Создание приложения Telegram...")
        application = Application.builder().token(BOT_TOKEN).build()
        
        print("🔧 Регистрация обработчиков...")
        
        # Обработчики команд
        application.add_handler(CommandHandler("start", hotel_bot.start))
        application.add_handler(CommandHandler("help", hotel_bot.help_command))
        application.add_handler(CommandHandler("admin", hotel_bot.admin_panel))
        application.add_handler(CommandHandler("makeadmin", hotel_bot.make_me_admin))
        
        # Обработчики сообщений
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, hotel_bot.handle_message))
        
        # Обработчики callback-запросов (кнопки)
        application.add_handler(CallbackQueryHandler(hotel_bot.handle_room_selection, pattern="^room_"))
        application.add_handler(CallbackQueryHandler(hotel_bot.handle_cancel_booking, pattern="^cancel_"))
        application.add_handler(CallbackQueryHandler(hotel_bot.handle_admin_cancel_booking, pattern="^admin_cancel_"))
        
        print("=" * 50)
        print("✅ СИСТЕМА ГОТОВА К РАБОТЕ")
        print(f"🤖 Бот: @hotel_booking_assistant_bot")
        print(f"🔑 Токен: {BOT_TOKEN[:10]}...")
        print("⏳ Запуск бота...")
        print("=" * 50)
        print("📱 Напишите боту в Telegram: /start")
        print("👑 Для админки: /makeadmin (тогда замени ID в коде!)")
        print("=" * 50)
        
        # Запускаем бота
        application.run_polling()
        
    except Exception as e:
        print(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        input("Нажми Enter для выхода...")

if __name__ == '__main__':
    main()