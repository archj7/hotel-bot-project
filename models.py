from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    first_name = Column(String(100))
    username = Column(String(100))
    phone = Column(String(20))
    is_admin = Column(Boolean, default=False)  # ← НОВОЕ ПОЛЕ!
    created_at = Column(DateTime, default=datetime.now)
    
    bookings = relationship("Booking", back_populates="user")

class HotelRoom(Base):
    __tablename__ = 'hotel_rooms'
    
    id = Column(Integer, primary_key=True)
    room_number = Column(String(10), unique=True, nullable=False)
    room_type = Column(String(50), nullable=False)
    price_per_night = Column(Float, nullable=False)
    capacity = Column(Integer, nullable=False)
    floor = Column(Integer)
    view_type = Column(String(50))
    has_balcony = Column(Boolean, default=False)
    is_available = Column(Boolean, default=True)
    description = Column(Text)
    amenities = Column(Text)
    
    bookings = relationship("Booking", back_populates="room")

class Booking(Base):
    __tablename__ = 'bookings'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    room_id = Column(Integer, ForeignKey('hotel_rooms.id'))
    check_in_date = Column(DateTime)
    check_out_date = Column(DateTime)
    total_price = Column(Float)
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=datetime.now)
    
    user = relationship("User", back_populates="bookings")
    room = relationship("HotelRoom", back_populates="bookings")