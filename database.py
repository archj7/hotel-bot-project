from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, HotelRoom
from config import DATABASE_URL

class DatabaseManager:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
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
    
    def book_room(self, room_number):
        room = self.get_room_by_number(room_number)
        if room and room.is_available:
            room.is_available = False
            self.session.commit()
            return True
        return False
    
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