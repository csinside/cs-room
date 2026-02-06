from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import datetime
from app.db.models import UserRequest, User, ReservedData
from app.authentication.users_handler import get_current_user
from app.db.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me")
async def read_user_me(current_user: User = Depends(get_current_user)):
    return current_user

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
        ReservedData.date == formData.date,
        ReservedData.start_time < formData.end_time,
        ReservedData.end_time < formData.start_time,
        ReservedData.owner != formData.request_by,
    ).first()
    
    if reserved_data:
        return False
    return True

# POST method for user to request a room reservation
@router.post('/request')
def reserve_room(
        formData: ReservationForm,
        current_user: any = Depends(get_current_user),
        db: Session = Depends(get_db)):

    if not is_room_available(formData, db):
        return {"status": "Failed", "message": "Room not available"}
    
    user = db.query(User).filter(User.username == current_user["username"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    result = UserRequest(
        request_by=user.username,
        title=formData.title,
        activities=formData.activities,
        propose=formData.propose,
        room_name=formData.room_name,
        date=formData.date,
        start_time=formData.start_time,
        end_time=formData.end_time,
        professor_approved="Pending",
        admin_approved="Pending",
        reason=""
    )

    db.add(result)
    db.commit()
    db.refresh(result)
    return {"status": "Success", "id": result.request_id}