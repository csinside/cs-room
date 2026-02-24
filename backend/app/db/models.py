import sqlalchemy as sa
import sqlalchemy.orm as so
from typing import List, Optional
import datetime
from .database import Base
import uuid

APP_NAMESPACE = uuid.UUID('123e4567-e89b-12d3-a456-426614174000')

def generate_uid(context):
    email = context.get_current_parameters().get("email")
    if not email:
        return None
    normalized = email.lower().strip()
    return str(uuid.uuid5(APP_NAMESPACE, normalized))
class User(Base):
    __tablename__ = "users"

    email: so.Mapped[str] = so.mapped_column(sa.String(100), primary_key=True)
    uid: so.Mapped[str] = so.mapped_column(sa.String, unique=True, index=True, default=generate_uid)
    hashed_password: so.Mapped[str] = so.mapped_column(sa.String)
    cmu_email: so.Mapped[Optional[str]] = so.mapped_column(sa.String(100), unique=True)
    role: so.Mapped[str] = so.mapped_column(sa.String)

    request_data: so.Mapped[List["ReservationRequest"]] = so.relationship(back_populates="requester")

class ReservationRequest(Base):
    __tablename__ = "request_data"

    request_id: so.Mapped[int] = so.mapped_column(sa.Integer, primary_key=True, index=True)
    # TODO cmu_email veriy
    #request_by: so.Mapped[str] = so.mapped_column(sa.ForeignKey("users.cmu_email"))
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
    # TODO cmu_email veriy
    #owner: so.Mapped[str] = so.mapped_column(sa.ForeignKey("users.cmu_email"))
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

    # Relationships
    requests: so.Mapped[List["ReservationRequest"]] = so.relationship(back_populates="room")
    images: so.Mapped[List["RoomImage"]] = so.relationship(back_populates="room")

class RoomImage(Base):
    __tablename__ = "room_images"

    id: so.Mapped[int] = so.mapped_column(sa.Integer, primary_key=True, index=True)
    room_name: so.Mapped[str] = so.mapped_column(sa.ForeignKey("rooms_data.room_name", ondelete="CASCADE"))
    image_name: so.Mapped[str] = so.mapped_column(sa.String)
    image_data: so.Mapped[bytes] = so.mapped_column(sa.LargeBinary, nullable=False)
    content_type: so.Mapped[str] = so.mapped_column(sa.String, nullable=False)

    room: so.Mapped["RoomData"] = so.relationship(back_populates="images")
