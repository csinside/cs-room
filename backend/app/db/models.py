import sqlalchemy as sa
import sqlalchemy.orm as so
from typing import List, Optional
import datetime
from .database import Base
import uuid
from app.config import settings

def generate_uid(context):
    email = context.get_current_parameters().get("email")
    if not email:
        return None
    normalized = email.lower().strip()
    return str(uuid.uuid5(settings.UID_MASK, normalized))
class User(Base):
    __tablename__ = "users"

    email: so.Mapped[str] = so.mapped_column(sa.String(100), primary_key=True)
    uid: so.Mapped[str] = so.mapped_column(sa.String, unique=True, index=True, default=generate_uid)
    hashed_password: so.Mapped[str] = so.mapped_column(sa.String)
    cmu_email: so.Mapped[Optional[str]] = so.mapped_column(sa.String(100), unique=True)
    role: so.Mapped[str] = so.mapped_column(sa.String)

    google_calendar_id: so.Mapped[Optional[str]] = so.mapped_column(sa.String, nullable=True)
    request_data: so.Mapped[List["ReservationRequest"]] = so.relationship(back_populates="requester", cascade="all, delete-orphan")

class ReservationRequest(Base):
    __tablename__ = "request_data"

    request_id: so.Mapped[int] = so.mapped_column(sa.Integer, primary_key=True, index=True)
    request_by: so.Mapped[str] = so.mapped_column(sa.ForeignKey("users.cmu_email"))
    request_at: so.Mapped[datetime.datetime] = so.mapped_column(sa.DateTime(timezone=True), server_default=sa.func.now())
    is_multiple_request: so.Mapped[bool] = so.mapped_column(sa.Boolean, default=False)
    multiple_request_details: so.Mapped[dict] = so.mapped_column(sa.JSON, default={})
    title: so.Mapped[str] = so.mapped_column(sa.String)
    propose: so.Mapped[str] = so.mapped_column(sa.String)
    room_name: so.Mapped[str] = so.mapped_column(sa.ForeignKey("rooms_data.room_name"), index=True)
    date: so.Mapped[datetime.date] = so.mapped_column(sa.Date)
    start_time: so.Mapped[datetime.time] = so.mapped_column(sa.Time)
    end_time: so.Mapped[datetime.time] = so.mapped_column(sa.Time)
    professor_approved: so.Mapped[str] = so.mapped_column(sa.String)
    admin_approved: so.Mapped[str] = so.mapped_column(sa.String)
    rejected_reason: so.Mapped[str] = so.mapped_column(sa.String)
    to_professor: so.Mapped[str] = so.mapped_column(sa.String)

    # Relationships
    requester: so.Mapped["User"] = so.relationship(back_populates="request_data")
    room: so.Mapped["RoomData"] = so.relationship(back_populates="requests")

class ReservedData(Base):
    __tablename__ = "reserved_data"

    id: so.Mapped[int] = so.mapped_column(sa.Integer, primary_key=True, index=True)
    reserved_id: so.Mapped[int] = so.mapped_column(
        sa.ForeignKey("request_data.request_id", ondelete="CASCADE")
    )
    owner: so.Mapped[str] = so.mapped_column(sa.ForeignKey("users.cmu_email"))
    date: so.Mapped[datetime.date] = so.mapped_column(sa.Date)
    room_name: so.Mapped[str] = so.mapped_column(sa.String)
    start_time: so.Mapped[datetime.time] = so.mapped_column(sa.Time)
    end_time: so.Mapped[datetime.time] = so.mapped_column(sa.Time)
    propose: so.Mapped[str] = so.mapped_column(sa.String)
    title: so.Mapped[str] = so.mapped_column(sa.String)
class RoomData(Base):
    __tablename__ = "rooms_data"

    room_name: so.Mapped[str] = so.mapped_column(sa.String, primary_key=True, unique=True, index=True)
    capacity: so.Mapped[int] = so.mapped_column(sa.Integer)
    type: so.Mapped[str] = so.mapped_column(sa.String)
    description: so.Mapped[str] = so.mapped_column(sa.String)
    
    google_calendar_id: so.Mapped[Optional[str]] = so.mapped_column(sa.String, nullable=True)

    # Relationships
    requests: so.Mapped[List["ReservationRequest"]] = so.relationship(back_populates="room")
    images: so.Mapped[List["RoomImage"]] = so.relationship(back_populates="room", cascade="all, delete-orphan")

class RoomImage(Base):
    __tablename__ = "room_images"

    id: so.Mapped[int] = so.mapped_column(sa.Integer, primary_key=True, index=True)
    room_name: so.Mapped[str] = so.mapped_column(sa.ForeignKey("rooms_data.room_name", ondelete="CASCADE", onupdate="CASCADE"))
    image_name: so.Mapped[str] = so.mapped_column(sa.String)
    content_type: so.Mapped[str] = so.mapped_column(sa.String, nullable=False)
    image_url: so.Mapped[Optional[str]] = so.mapped_column(sa.String, nullable=True) 
    room: so.Mapped["RoomData"] = so.relationship(back_populates="images")

class GoogleEventData(Base):
    __tablename__ = "events_data"

    id: so.Mapped[int] = so.mapped_column(sa.Integer, primary_key=True)
    reserved_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey("request_data.request_id", ondelete="CASCADE"))
    room_name: so.Mapped[int] = so.mapped_column(sa.ForeignKey("rooms_data.room_name", ondelete="CASCADE", onupdate="CASCADE"))
    google_event_id: so.Mapped[str] = so.mapped_column(sa.String, unique=True)
    is_user_sync: so.Mapped[bool] = so.mapped_column(sa.Boolean)
    is_room_sync: so.Mapped[bool] = so.mapped_column(sa.Boolean)
