import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    CallbackQueryHandler, ContextTypes, filters
)

from database import DatabaseManager
from keyboards import get_main_keyboard, get_room_types_keyboard, create_rooms_keyboard, create_cancel_keyboard
from config import BOT_TOKEN
from models import HotelRoom

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class HotelBot:
    def __init__(self):
        self.db = DatabaseManager()
        self.db.add_sample_data()
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # Регистрируем/получаем пользователя
        user = update.effective_user
        self.db.get_or_create_user(
            telegram_id=user.id,
            first_name=user.first_name,
            username=user.username
        )
        
        await update.message.reply_text(
            "🏨 Добро пожаловать в систему бронирования гостиницы!\n"
            "Выберите действие из меню ниже:",
            reply_markup=get_main_keyboard()
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = """
        📖 **Доступные команды:**
        
        📋 Список номеров - показать все доступные номера
        🔍 Поиск номера - поиск по типу номера
        💼 Забронировать - забронировать конкретный номер
        ❌ Мои брони - посмотреть и отменить свои брони
        📊 Статистика - информация о номерах
        
        Также вы можете использовать команды:
        /start - начать работу
        /help - показать эту справку
        """
        await update.message.reply_text(help_text, reply_markup=get_main_keyboard())
    
    async def show_rooms(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        rooms = self.db.get_available_rooms()
        
        if not rooms:
            await update.message.reply_text("❌ Нет доступных номеров.")
            return
        
        message = "🏨 **Доступные номера:**\n\n"
        for room in rooms:
            message += (
                f"🔹 **Номер {room.room_number}**\n"
                f"   Тип: {room.room_type}\n"
                f"   Цена: {room.price_per_night} руб/ночь\n"
                f"   Вместимость: {room.capacity} чел.\n"
                f"   Описание: {room.description}\n\n"
            )
        
        await update.message.reply_text(message)
    
    async def search_rooms(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Выберите тип номера для поиска:",
            reply_markup=get_room_types_keyboard()
        )
    
    async def handle_room_type(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        room_type = update.message.text
        
        if room_type == "↩️ Назад":
            await update.message.reply_text(
                "Главное меню:",
                reply_markup=get_main_keyboard()
            )
            return
        
        if room_type == "All Types":
            rooms = self.db.get_available_rooms()
        else:
            rooms = self.db.get_rooms_by_type(room_type)
        
        if not rooms:
            await update.message.reply_text(f"❌ Нет доступных номеров типа '{room_type}'.")
            return
        
        message = f"🏨 **Найдены номера ({room_type}):**\n\n"
        for room in rooms:
            message += (
                f"🔹 **Номер {room.room_number}**\n"
                f"   Цена: {room.price_per_night} руб/ночь\n"
                f"   Вместимость: {room.capacity} чел.\n"
                f"   {room.description}\n\n"
            )
        
        await update.message.reply_text(message)
    
    async def book_room_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        rooms = self.db.get_available_rooms()
        
        if not rooms:
            await update.message.reply_text("❌ Нет доступных номеров для бронирования.")
            return
        
        await update.message.reply_text(
            "Выберите номер для бронирования:",
            reply_markup=create_rooms_keyboard(rooms)
        )
    
    async def handle_room_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        
        room_number = query.data.replace("room_", "")
        room = self.db.get_room_by_number(room_number)
        user = query.from_user
        
        if room and room.is_available:
            # Бронируем с привязкой к пользователю
            success = self.db.book_room(room_number, user.id)
            if success:
                await query.edit_message_text(
                    f"✅ Номер {room_number} успешно забронирован!\n"
                    f"Тип: {room.room_type}\n"
                    f"Цена: {room.price_per_night} руб/ночь\n"
                    f"Забронировано на: {user.first_name}"
                )
            else:
                await query.edit_message_text("❌ Ошибка при бронировании номера.")
        else:
            await query.edit_message_text("❌ Этот номер уже забронирован или не существует.")
    
    async def show_statistics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        rooms = self.db.session.query(HotelRoom).all()
        available_rooms = [r for r in rooms if r.is_available]
        booked_rooms = [r for r in rooms if not r.is_available]
        
        stats_text = (
            "📊 **Статистика гостиницы:**\n\n"
            f"🏨 Всего номеров: {len(rooms)}\n"
            f"✅ Свободных: {len(available_rooms)}\n"
            f"❌ Забронированных: {len(booked_rooms)}\n\n"
            f"💵 Средняя цена: {sum(r.price_per_night for r in rooms) / len(rooms):.2f} руб."
        )
        
        await update.message.reply_text(stats_text)
    
    async def cancel_booking_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показываем только брони текущего пользователя"""
        user = update.effective_user
        booked_rooms = self.db.get_user_bookings(user.id)
        
        if not booked_rooms:
            await update.message.reply_text("❌ У вас нет забронированных номеров.")
            return
        
        message = "🚫 **Ваши забронированные номера:**\n\n"
        for room in booked_rooms:
            message += f"🔸 Номер {room.room_number} - {room.room_type}\n"
        
        message += "\nВыберите номер для отмены брони:"
        
        await update.message.reply_text(
            message,
            reply_markup=create_cancel_keyboard(booked_rooms)
        )
    
    async def handle_cancel_booking(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отмена брони с проверкой пользователя"""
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
        room = self.db.get_room_by_number(room_number)
        
        if room and not room.is_available:
            # Проверяем что отменяет тот же пользователь
            if room.user_id == user.id:
                success = self.db.cancel_booking(room_number, user.id)
                if success:
                    await query.edit_message_text(
                        f"✅ Бронь номера {room_number} отменена!\n"
                        f"Теперь номер {room.room_number} ({room.room_type}) снова доступен для бронирования."
                    )
                else:
                    await query.edit_message_text("❌ Ошибка при отмене брони.")
            else:
                await query.edit_message_text("❌ Вы не можете отменить чужую бронь!")
        else:
            await query.edit_message_text("❌ Этот номер не забронирован или не существует.")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        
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
                "Используйте кнопки меню для навигации.",
                reply_markup=get_main_keyboard()
            )

def main():
    hotel_bot = HotelBot()
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", hotel_bot.start))
    application.add_handler(CommandHandler("help", hotel_bot.help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, hotel_bot.handle_message))
    application.add_handler(CallbackQueryHandler(hotel_bot.handle_room_selection, pattern="^room_"))
    application.add_handler(CallbackQueryHandler(hotel_bot.handle_cancel_booking, pattern="^cancel_"))
    
    # Запуск бота
    print("Бот запущен...")
    application.run_polling()

if __name__ == '__main__':
    main()