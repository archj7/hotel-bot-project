from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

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
    
    def __repr__(self):
        return f"Room {self.room_number} ({self.room_type})"

# Уберите эти строки, если они есть:
# engine = create_engine('sqlite:///hotels.db')
# Base.metadata.create_all(engine)
# Session = sessionmaker(bind=engine)
# session = Session()