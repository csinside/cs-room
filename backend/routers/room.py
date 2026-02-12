from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.models import RoomData, ReservedData
from app.db.database import get_db

router = APIRouter(tags=["Room"], prefix="/room")


@router.get("/all_room")
def get_all_room_data(db: Session = Depends(get_db)):
    all_room = db.query(RoomData).order_by(RoomData.room_name).all()
    if not all_room:
        return {"message": "No Room Data"}
    return all_room

@router.get("/{room_name}")
def get_room_data(room_name: str, db: Session = Depends(get_db)):
    room = db.query(RoomData).filter(RoomData.room_name == room_name).first()
    if not room:
        return {"status":"failed", "message":"No room found"}

    return room

@router.get('/{room_name}/reservation')
def get_reservation_data(room_name: str, date: date, db: Session = Depends(get_db)):
    data = db.query(ReservedData).filter(
        ReservedData.room_name == room_name,
        ReservedData.date == date
    ).order_by(ReservedData.end_time).all()
    
    if not data:
        return {"status": "success", "message": f"Room is free on {date}", "data": []}
    return data
