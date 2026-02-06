from sqlalchemy import Column, ForeignKey, String, Integer, Time, Date
from sqlalchemy.orm import validates
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    username = Column(String, primary_key=True, unique=True, index=True)
    hashed_password = Column(String)
    email = Column(String(100), unique=True)
    role = Column(String)

    @validates('email')
    def validate_email(self, key, email):
        if not email or '@' not in email:
            raise ValueError("Invalid email format")
        return email

    user_requests = relationship("UserRequest", back_populates="requester")

# Table 1
# For storing user requests


class UserRequest(Base):
    __tablename__ = "user_requests"
    request_id = Column(Integer, primary_key=True, index=True)
    request_by = Column(String, ForeignKey("users.username"))
    title = Column(String)
    activities = Column(ARRAY(String))
    propose = Column(String)
    room_name = Column(String, ForeignKey("rooms_data.room_name"), index=True)
    date = Column(Date)
    start_time = Column(Time)
    end_time = Column(Time)
    professor_approved = Column(String)
    admin_approved = Column(String)
    reason = Column(String)

    requester = relationship("User", back_populates="user_requests")
    room = relationship("RoomData", back_populates="requests")

# Table 2
# For storing reservation on specific dateW


class ReservedData(Base):
    __tablename__ = "reserved_data"
    id = Column(Integer, primary_key=True, index=True)
    owner = Column(String, ForeignKey("users.username"))
    date = Column(Date)
    room_name = Column(String)
    start_time = Column(Time)
    end_time = Column(Time)

# Table 3
# store room data for frontend to display
# admin can change later


class RoomData(Base):
    __tablename__ = "rooms_data"
    room_name = Column(String, primary_key=True, unique=True, index=True)
    capacity = Column(Integer)
    type = Column(String)
    utility = Column(ARRAY(String))

    requests = relationship("UserRequest", back_populates="room")
    images = relationship("RoomImage", back_populates="room")

# Table 4
# store images for each room


class RoomImage(Base):
    __tablename__ = "room_images"

    id = Column(Integer, primary_key=True, index=True)
    room_name = Column(String, ForeignKey(
        "rooms_data.room_name", ondelete="CASCADE"))
    image_url = Column(String, nullable=False)

    room = relationship("RoomData", back_populates="images")
