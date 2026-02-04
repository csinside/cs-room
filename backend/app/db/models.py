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

# Table 1
# For storing user requests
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

# Table 2
# For storing reservation on specific date
# room_data store as JSON in term of
#     room_1
#     :{
#         [False,False,..]
#
#         Explain:
#         Index 0 = 06.00 = False (means at 06.00 room_1 has no reservation yet.)
#         Index 1 = 07.00
#         Index 2 = 08.00
#         .
#         .
#         .
#         Index 14 = 20.00
#     }
# }
class ReservedData(Base):
    __tablename__ = "reserved_data"
    id = Column(Integer, primary_key=True, index=True)
    owner = Column(String, ForeignKey("users.username"))
    date = Column(Date)
    room_data = Column(MutableDict.as_mutable(JSONB))

# Table 3
# store room data for frontend to display
# admin can change later
class RoomData(Base):
    __tablename__ = "rooms_data"
    room_name = Column(String, primary_key=True, unique=True, index=True)
    capacity = Column(Integer)
    type = Column(String)
    utility = Column(ARRAY(String))

    requests = relationship("ReservationRequest", back_populates="room")
    images = relationship("RoomImage", back_populates="room")
    
# Table 4
# store images for each room
class RoomImage(Base):
    __tablename__ = "room_images"

    id = Column(Integer, primary_key=True, index=True)
    room_name = Column(String, ForeignKey("rooms_data.room_name", ondelete="CASCADE"))
    image_url = Column(String, nullable=False)

    room = relationship("RoomsData", back_populates="images")