from pydantic import BaseModel
import datetime
from fastapi import APIRouter, Depends, HTTPException
from app.models import ReservationRequest, User, Rooms
from app.users_handler import get_current_user
from app.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(
    tags=['Reservation'],
    prefix="/reservation")


class ReservationForm(BaseModel):
    room_id: str
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time


def is_room_available(formData: ReservationForm, db: Session = Depends(get_db)):
    room_record = db.query(Rooms).filter(
        Rooms.room_id == formData.room_id,
        Rooms.date == formData.date
    ).first()
    if not room_record:
        return True
    st_idx = formData.start_time.hour - 6
    ed_idx = formData.end_time.hour - 6
    times_list = room_record.times
    for i in range(st_idx, ed_idx):
        if times_list[i] == True:
            return False

    return True


@router.post('/')
def reserve_room(
        formData: ReservationForm,
        current_user: any = Depends(get_current_user),
        db: Session = Depends(get_db)):

    if not (is_room_available(formData, db)):
        return {"status": "Failed", "message": "Room not available"}

    user = db.query(User).filter(User.username == current_user["username"]).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    room_record = db.query(Rooms).filter(
        Rooms.room_id == formData.room_id,
        Rooms.date == formData.date
    ).first()

    if not room_record:
        room_record = Rooms(
            room_id=formData.room_id,
            date=formData.date,
            times=[False]*15
        )
        db.add(room_record)
        db.flush()


    st_idx = formData.start_time.hour - 6
    ed_idx = formData.end_time.hour - 6
    updated_times = list(room_record.times)
    for i in range(st_idx, ed_idx):
        updated_times[i] = True

    room_record.times = updated_times 

    result = ReservationRequest(
        room_id=formData.room_id,
        date=formData.date,
        start_time=formData.start_time,
        end_time=formData.end_time,
        user_id=user.id,
        status="Wait For Acceptance"
    )

    db.add(result)
    db.commit()
    db.refresh(result)
    return {"status": "Success", "id": result.id}
