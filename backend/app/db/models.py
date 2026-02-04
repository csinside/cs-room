from sqlalchemy import Column, ForeignKey, String, Integer, Time, Date
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    username = Column(String, primary_key=True, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String)

    user_requests = relationship("ReservationRequest", back_populates="requester")


class ReservationRequest(Base):
    __tablename__ = "reservation_request"
    request_id = Column(Integer, primary_key=True, index=True)
    request_by = Column(String, ForeignKey("users.username"))
    title = Column(String)
    activities = Column(ARRAY(String))
    propose = Column(String)
    room_name = Column(String, ForeignKey("rooms_data.room_name"), index=True)
    date = Column(Date)
    start_time = Column(Time)
    end_time = Column(Time)
    status = Column(String)
    reason = Column(String)

    requester = relationship("User", back_populates="user_requests")
    room = relationship("RoomsData", back_populates="requests")


class ReservedData(Base):
    __tablename__ = "reserved_data"
    id = Column(Integer, primary_key=True, index=True)
    owner = Column(String, ForeignKey("users.username"))
    date = Column(Date)
    room_data = Column(MutableDict.as_mutable(JSONB))


class RoomsData(Base):
    __tablename__ = "rooms_data"
    room_name = Column(String, primary_key=True, unique=True, index=True)
    capacity = Column(Integer)
    type = Column(String)
    utility = Column(ARRAY(String))

    requests = relationship("ReservationRequest", back_populates="room")
    images = relationship("RoomImage", back_populates="room")
    

class RoomImage(Base):
    __tablename__ = "room_images"

    id = Column(Integer, primary_key=True, index=True)
    room_name = Column(String, ForeignKey("rooms_data.room_name", ondelete="CASCADE"))
    image_url = Column(String, nullable=False)

    room = relationship("RoomsData", back_populates="images")