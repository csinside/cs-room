from sqlalchemy import Column, ForeignKey, String, Integer, Time, Date
from sqlalchemy.dialects.postgresql import JSONB 
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

    user_requests = relationship("ReservationRequest", back_populates="owner")


class ReservationRequest(Base):
    __tablename__ = "user_requests"
    id = Column(Integer, primary_key=True, index=True)
    request_by = Column(String, ForeignKey("users.username"))
    room_name = Column(String, index=True)
    date = Column(Date)
    start_time = Column(Time)
    end_time = Column(Time)
    status = Column(String)

    owner = relationship("User", back_populates="user_requests")


class ReservedData(Base):
    __tablename__ = "reserved_room"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date)
    room_data = Column(MutableDict.as_mutable(JSONB))

class RoomsData(Base):
    __tablename__ = "rooms_data"
    id = Column(Integer, primary_key=True, index=True)
    room_name = Column(String)
    capacity = Column(Integer)
    type = Column(String)
    
