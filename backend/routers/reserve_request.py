from pydantic import BaseModel
import datetime
from fastapi import APIRouter, Depends, HTTPException
from app.db.models import ReservationRequest, User, ReservedData
from app.authentication.users_handler import get_current_user
from app.db.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(
    tags=['Reservation'],
    prefix="/reservation")


class ReservationForm(BaseModel):
    request_id : int
    request_by : str
    title : str
    activities : list[str] | None
    propose : str
    room_name : str
    date : datetime.date
    start_time : datetime.time
    end_time : datetime.time

def is_room_available(formData: ReservationForm, db: Session = Depends(get_db)):
    reserved_data = db.query(ReservedData).filter(
        ReservedData.date == formData.date
    ).first()
    if not reserved_data:
        return True
    times_list = reserved_data.room_data.get(formData.room_name)
    if not times_list:
        return True
    st_idx = formData.start_time.hour - 6
    ed_idx = formData.end_time.hour - 6
    for i in range(st_idx, ed_idx):
        if 0 <= i < len(times_list):
            if times_list[i] is True:
                return False
    return True


# POST method for user to request a room reservation
# 1) Check if request is possible
# 2) Get username from database(User) and Reserved Data from database(ReservedData)
# 3) IF in that date "has no" data
# 4) ELSE IF in that date "has" data but has no room data
# 5) Add new data to DB
@router.post('/')
def reserve_room(
        formData: ReservationForm,
        current_user: any = Depends(get_current_user),
        db: Session = Depends(get_db)):

    # 1)
    if not is_room_available(formData, db):
        return {"status": "Failed", "message": "Room not available"}
    
    # 2)
    user = db.query(User).filter(User.username == current_user["username"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    reserved_data = db.query(ReservedData).filter(
        ReservedData.date == formData.date
    ).first()

    # 3)
    if not reserved_data:
        new_data = ReservedData(
            date=formData.date,
            room_data={formData.room_name: [False] * 15}
        )
        db.add(new_data)
        db.flush()
    # 4)
    elif formData.room_name not in reserved_data.room_data:
        reserved_data.room_data[formData.room_name] = [False] * 15

    result = ReservationRequest(
        request_by=user.username,
        title=formData.title,
        activities=formData.activities,
        propose=formData.propose,
        room_name=formData.room_name,
        date=formData.date,
        start_time=formData.start_time,
        end_time=formData.end_time,
        status="Pending",
        reason=""
    )

    db.add(result)
    db.commit()
    db.refresh(result)
    return {"status": "Success", "id": result.request_id}
