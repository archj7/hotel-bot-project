from sqlalchemy import create_engine, and_, or_
from sqlalchemy.orm import sessionmaker
from models import Base, HotelRoom, User, Booking
from config import DATABASE_URL
from datetime import datetime, timedelta

class DatabaseManager:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    # ==================== МЕТОДЫ ДЛЯ ПОЛЬЗОВАТЕЛЕЙ ====================
    
    def get_or_create_user(self, telegram_id, first_name, username):
        """Получить или создать пользователя"""
        user = self.session.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            user = User(
                telegram_id=telegram_id,
                first_name=first_name,
                username=username
            )
            self.session.add(user)
            self.session.commit()
        return user
    
    def make_user_admin(self, telegram_id):
        """Назначить пользователя администратором"""
        user = self.session.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            user.is_admin = True
            self.session.commit()
            return True
        return False
    
    def get_user_by_telegram_id(self, telegram_id):
        """Получить пользователя по Telegram ID"""
        return self.session.query(User).filter(User.telegram_id == telegram_id).first()
    
    def get_all_users(self):
        """Получить всех пользователей (для админа)"""
        return self.session.query(User).order_by(User.created_at.desc()).all()
    
    # ==================== МЕТОДЫ ДЛЯ НОМЕРОВ ====================
    
    def get_available_rooms(self):
        """Получить все доступные номера"""
        return self.session.query(HotelRoom).filter(HotelRoom.is_available == True).all()
    
    def get_rooms_by_type(self, room_type):
        """Получить номера по типу"""
        return self.session.query(HotelRoom).filter(
            HotelRoom.room_type == room_type,
            HotelRoom.is_available == True
        ).all()
    
    def get_rooms_by_filters(self, room_type=None, min_price=None, max_price=None, capacity=None):
        """Расширенный поиск номеров с фильтрами"""
        query = self.session.query(HotelRoom).filter(HotelRoom.is_available == True)
        
        if room_type and room_type != "All Types":
            query = query.filter(HotelRoom.room_type == room_type)
        if min_price:
            query = query.filter(HotelRoom.price_per_night >= min_price)
        if max_price:
            query = query.filter(HotelRoom.price_per_night <= max_price)
        if capacity:
            query = query.filter(HotelRoom.capacity >= capacity)
            
        return query.all()
    
    def get_room_by_number(self, room_number):
        """Получить номер по номеру комнаты"""
        return self.session.query(HotelRoom).filter(HotelRoom.room_number == room_number).first()
    
    def get_room_by_id(self, room_id):
        """Получить номер по ID"""
        return self.session.query(HotelRoom).filter(HotelRoom.id == room_id).first()
    
    def get_all_rooms(self):
        """Получить все номера (для админа)"""
        return self.session.query(HotelRoom).order_by(HotelRoom.room_number).all()
    
    # ==================== МЕТОДЫ ДЛЯ БРОНИРОВАНИЙ ====================
    
    def create_booking(self, room_number, user_id, nights=1):
        """Создать бронирование"""
        room = self.get_room_by_number(room_number)
        if room and room.is_available:
            # Создаем бронь
            booking = Booking(
                user_id=user_id,
                room_id=room.id,
                check_in_date=datetime.now(),
                check_out_date=datetime.now() + timedelta(days=nights),
                total_price=room.price_per_night * nights
            )
            room.is_available = False
            
            self.session.add(booking)
            self.session.commit()
            return booking
        return None
    
    def get_user_bookings(self, user_id):
        """Получить бронирования пользователя"""
        return self.session.query(Booking).join(HotelRoom).filter(
            and_(
                Booking.user_id == user_id,
                Booking.status == 'active'
            )
        ).all()
    
    def get_booking_by_id(self, booking_id):
        """Получить бронирование по ID"""
        return self.session.query(Booking).filter(Booking.id == booking_id).first()
    
    def get_all_bookings(self):
        """Получить все бронирования (для админа)"""
        return self.session.query(Booking).order_by(Booking.created_at.desc()).all()
    
    def cancel_booking(self, room_number, user_id):
        """Отмена брони пользователем"""
        room = self.get_room_by_number(room_number)
        if room:
            # Находим активную бронь этого пользователя для этого номера
            booking = self.session.query(Booking).filter(
                and_(
                    Booking.room_id == room.id,
                    Booking.user_id == user_id,
                    Booking.status == 'active'
                )
            ).first()
            
            if booking:
                booking.status = 'cancelled'
                room.is_available = True
                self.session.commit()
                return True
        return False
    
    def admin_cancel_booking(self, booking_id):
        """Отмена брони администратором"""
        booking = self.session.query(Booking).filter(Booking.id == booking_id).first()
        if booking and booking.status == 'active':
            booking.status = 'cancelled'
            booking.room.is_available = True
            self.session.commit()
            return True
        return False
    
    # ==================== СТАТИСТИКА ====================
    
    def get_statistics(self):
        """Получить статистику гостиницы"""
        stats = {
            'total_rooms': self.session.query(HotelRoom).count(),
            'available_rooms': self.session.query(HotelRoom).filter(HotelRoom.is_available == True).count(),
            'booked_rooms': self.session.query(HotelRoom).filter(HotelRoom.is_available == False).count(),
            'total_users': self.session.query(User).count(),
            'total_bookings': self.session.query(Booking).count(),
            'active_bookings': self.session.query(Booking).filter(Booking.status == 'active').count(),
            'cancelled_bookings': self.session.query(Booking).filter(Booking.status == 'cancelled').count(),
        }
        
        # Средняя цена
        rooms = self.session.query(HotelRoom).all()
        if rooms:
            stats['avg_price'] = sum(r.price_per_night for r in rooms) / len(rooms)
        else:
            stats['avg_price'] = 0
            
        # Самый популярный тип номера
        from sqlalchemy import func
        popular_type = self.session.query(
            HotelRoom.room_type, 
            func.count(Booking.id)
        ).join(Booking).group_by(HotelRoom.room_type).order_by(func.count(Booking.id).desc()).first()
        
        if popular_type:
            stats['popular_room_type'] = popular_type[0]
            stats['popular_room_count'] = popular_type[1]
        else:
            stats['popular_room_type'] = "Нет данных"
            stats['popular_room_count'] = 0
            
        return stats
    
    # ==================== ТЕСТОВЫЕ ДАННЫЕ ====================
    
    def add_sample_data(self):
        """Добавление тестовых данных"""
        # Проверяем, есть ли уже данные
        if self.session.query(HotelRoom).count() > 0:
            return  # Данные уже есть
        
        sample_rooms = [
            HotelRoom(
                room_number="101", room_type="Standard", price_per_night=2500, capacity=2,
                floor=1, view_type="city", has_balcony=False,
                description="Стандартный номер с видом на город",
                amenities='["WiFi", "TV", "Кондиционер"]'
            ),
            HotelRoom(
                room_number="102", room_type="Luxury", price_per_night=5000, capacity=2,
                floor=1, view_type="sea", has_balcony=True,
                description="Люкс номер с видом на море",
                amenities='["WiFi", "TV", "Кондиционер", "Мини-бар", "Джакузи"]'
            ),
            HotelRoom(
                room_number="201", room_type="Standard", price_per_night=2700, capacity=3,
                floor=2, view_type="garden", has_balcony=False,
                description="Стандартный номер для семьи",
                amenities='["WiFi", "TV", "Кондиционер", "Холодильник"]'
            ),
            HotelRoom(
                room_number="202", room_type="Suite", price_per_night=7500, capacity=4,
                floor=2, view_type="sea", has_balcony=True,
                description="Президентский люкс",
                amenities='["WiFi", "TV", "Кондиционер", "Мини-бар", "Джакузи", "Балкон"]'
            ),
            HotelRoom(
                room_number="301", room_type="Economy", price_per_night=1800, capacity=1,
                floor=3, view_type="city", has_balcony=False,
                description="Эконом номер для одного человека",
                amenities='["WiFi", "TV"]'
            ),
            HotelRoom(
                room_number="302", room_type="Family", price_per_night=3500, capacity=5,
                floor=3, view_type="garden", has_balcony=True,
                description="Семейный номер с двумя комнатами",
                amenities='["WiFi", "TV", "Кондиционер", "Холодильник", "Микроволновка"]'
            ),
            HotelRoom(
                room_number="401", room_type="Business", price_per_night=4500, capacity=2,
                floor=4, view_type="city", has_balcony=True,
                description="Бизнес номер с рабочим столом",
                amenities='["WiFi", "TV", "Кондиционер", "Мини-бар", "Рабочий стол", "Принтер"]'
            )
        ]
        
        for room in sample_rooms:
            if not self.get_room_by_number(room.room_number):
                self.session.add(room)
        
        # Добавляем тестового администратора (замените на свой Telegram ID)
        admin_id = 1193060523  # ← ЗАМЕНИТЕ НА ВАШ TELEGRAM ID!
        admin_user = self.get_or_create_user(admin_id, "Администратор", "admin")
        if admin_user:
            admin_user.is_admin = True
        
        self.session.commit()
        print(f"✅ Добавлено {len(sample_rooms)} тестовых номеров")
    
    # ==================== УТИЛИТЫ ====================
    
    def reset_database(self):
        """Сброс всей базы данных (только для разработки!)"""
        self.session.query(Booking).delete()
        self.session.query(HotelRoom).delete()
        self.session.query(User).delete()
        self.session.commit()
        print("✅ База данных полностью очищена")
        
        # Добавляем тестовые данные заново
        self.add_sample_data()