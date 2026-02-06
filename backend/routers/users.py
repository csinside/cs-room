from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.db.models import RoomData, UserRequest, User, ReservedData
from app.authentication.users_handler import get_current_user
from app.db.database import get_db
from sqlalchemy.orm import Session
import datetime
from dateutil.relativedelta import relativedelta

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


class ReservationForm(BaseModel):
    request_id: int
    request_by: str
    title: str
    activities: list[str] | None
    propose: str
    room_name: str
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time
    frequency: str | None
    every: int | None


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
@router.post("/request")
def request_preview(
    formData: ReservationForm,
    db: Session = Depends(get_db)
):

    target_room = db.query(RoomData).filter(RoomData.room_name == formData.room_name).first() 
    if not target_room: 
        return {"status": "Failed", "message": f"There is no room : {formData.room_name}"}
    
    delta_map = {
        "daily": relativedelta(days=1),
        "weekly": relativedelta(weeks=1),
        "monthly": relativedelta(months=1),
        "yearly": relativedelta(years=1),
        "None": relativedelta(days=0)
    }

    delta = delta_map.get(formData.frequency)
        
    repeat = formData.every if formData.frequency != "None" else 1

    success = []
    failed = []

    current_date = formData.date

    for _ in range(repeat):
        temp_form = formData.copy(update={"date": current_date})

        if is_room_available(temp_form, db):
            success.append(temp_form)
        else:
            failed.append({
                "date": current_date,
                "room": formData.room_name,
                "time": f"{formData.start_time}-{formData.end_time}"
            })

        current_date += delta

    return {
        "success": success,
        "failed": failed
    }

@router.post("/request/confirm")
def confirm_request(
    requests: list[ReservationForm],
    current_user: any = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == current_user["username"]
    ).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    for req in requests:
        db.add(UserRequest(
            request_by=user.username,
            title=req.title,
            activities=req.activities,
            propose=req.propose,
            room_name=req.room_name,
            date=req.date,
            start_time=req.start_time,
            end_time=req.end_time,
            professor_approved="Pending",
            admin_approved="Pending",
            reason=""
        ))

    db.commit()

    return {"status": "Success", "created": len(requests)}


@router.get("/me")
async def read_user_me(current_user: User = Depends(get_current_user)):
    return current_user
