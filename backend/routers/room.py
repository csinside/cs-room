from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.models import RoomData, ReservedData
from app.db.database import get_db
from sqlalchemy import select

router = APIRouter(tags=["Room"], prefix="/room")

@router.get("")
def get_all_room_data(
    db: Session = Depends(get_db),
    room_name: Optional[str] = None,
    room_type: Optional[list[str]] = Query(None),
    capacity: Optional[int] = None,
):
    statement = select(RoomData).order_by(RoomData.room_name)
    
    if room_name:
        statement = statement.where(RoomData.room_name.ilike(f"%{room_name}%"))
    
    if room_type:
        statement = statement.where(RoomData.type.in_(room_type))
        
    if capacity:
        statement = statement.where(RoomData.capacity >= capacity)
    
    all_room = db.execute(statement).scalars().all()
    
    return all_room


@router.get('/{room_name}/reservation')
def get_reservation_data(room_name: str, date: date, db: Session = Depends(get_db)):
    # Filtering for specific room and date using 2.0 style
    statement = (
        select(ReservedData)
        .where(
            ReservedData.room_name == room_name,
            ReservedData.date == date
        )
        .order_by(ReservedData.end_time)
    )
    data = db.execute(statement).scalars().all()

    if not data:
        # Returning an empty list is better for frontends than just a message
        return {"status": "success", "message": f"Room is free on {date}", "data": []}

    return data
