from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, HotelRoom, User
from config import DATABASE_URL

class DatabaseManager:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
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
    
    def book_room(self, room_number, user_id):
        """Бронирование номера с привязкой к пользователю"""
        room = self.get_room_by_number(room_number)
        if room and room.is_available:
            room.is_available = False
            room.user_id = user_id
            self.session.commit()
            return True
        return False
    
    def cancel_booking(self, room_number, user_id):
        """Отмена брони только если пользователь совпадает"""
        room = self.get_room_by_number(room_number)
        if room and not room.is_available and room.user_id == user_id:
            room.is_available = True
            room.user_id = None
            self.session.commit()
            return True
        return False
    
    def get_user_bookings(self, user_id):
        """Получить бронирования конкретного пользователя"""
        return self.session.query(HotelRoom).filter(
            HotelRoom.user_id == user_id,
            HotelRoom.is_available == False
        ).all()
    
    def get_booked_rooms(self):
        """Получить все забронированные номера"""
        return self.session.query(HotelRoom).filter(HotelRoom.is_available == False).all()
    
    # Остальные методы остаются без изменений
    def get_available_rooms(self):
        return self.session.query(HotelRoom).filter(HotelRoom.is_available == True).all()
    
    def get_rooms_by_type(self, room_type):
        return self.session.query(HotelRoom).filter(
            HotelRoom.room_type == room_type,
            HotelRoom.is_available == True
        ).all()
    
    def get_room_by_number(self, room_number):
        return self.session.query(HotelRoom).filter(
            HotelRoom.room_number == room_number
        ).first()
    
    def add_sample_data(self):
        """Добавление тестовых данных"""
        sample_rooms = [
            HotelRoom(
                room_number="101",
                room_type="Standard",
                price_per_night=2500.0,
                capacity=2,
                description="Стандартный номер с видом на город",
                amenities='["WiFi", "TV", "Кондиционер"]'
            ),
            HotelRoom(
                room_number="102",
                room_type="Luxury",
                price_per_night=5000.0,
                capacity=2,
                description="Люкс номер с видом на море",
                amenities='["WiFi", "TV", "Кондиционер", "Мини-бар", "Джакузи"]'
            ),
            HotelRoom(
                room_number="201",
                room_type="Standard",
                price_per_night=2700.0,
                capacity=3,
                description="Стандартный номер для семьи",
                amenities='["WiFi", "TV", "Кондиционер", "Холодильник"]'
            ),
            HotelRoom(
                room_number="202",
                room_type="Suite",
                price_per_night=7500.0,
                capacity=4,
                description="Президентский люкс",
                amenities='["WiFi", "TV", "Кондиционер", "Мини-бар", "Джакузи", "Балкон"]'
            )
        ]
        
        for room in sample_rooms:
            if not self.get_room_by_number(room.room_number):
                self.session.add(room)
        
        self.session.commit()