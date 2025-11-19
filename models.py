from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    first_name = Column(String(100))
    username = Column(String(100))
    
    # Связь с бронированиями
    bookings = relationship("HotelRoom", back_populates="user")

class HotelRoom(Base):
    __tablename__ = 'hotel_rooms'
    
    id = Column(Integer, primary_key=True)
    room_number = Column(String(10), unique=True, nullable=False)
    room_type = Column(String(50), nullable=False)
    price_per_night = Column(Float, nullable=False)
    capacity = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)
    description = Column(Text)
    amenities = Column(Text)
    
    # Добавляем связь с пользователем
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    user = relationship("User", back_populates="bookings")
    
    def __repr__(self):
        return f"Room {self.room_number} ({self.room_type})"