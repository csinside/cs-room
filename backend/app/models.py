from sqlalchemy import Column, ForeignKey, String, Integer, Time, Date, Boolean, JSON
from sqlalchemy.orm import relationship
from .database import Base, engine


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

    reservations = relationship("ReservationRequest", back_populates="owner")


class ReservationRequest(Base):
    __tablename__ = "reservations"
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(String, index=True)
    date = Column(Date)
    start_time = Column(Time)
    end_time = Column(Time)
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String)

    owner = relationship("User", back_populates="reservations")


class Rooms(Base):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date)
    room_id = Column(String, index=True)
    times = Column(JSON, default=lambda: [False]*15)
    
    images = relationship("RoomImages", back_populates="room", cascade="all, delete-orphan")


class RoomImages(Base):
    __tablename__ = "rooms_images"
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String)    
    room_id = Column(Integer, ForeignKey("rooms.id"))

    room = relationship("Rooms", back_populates="images")


Base.metadata.create_all(bind=engine)
