from sqlalchemy import delete, or_, select, and_
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from app.db.models import RoomData, ReservationRequest, User, ReservedData
from app.authentication.users_handler import get_current_user
from app.db.database import get_db
from sqlalchemy.orm import Session
from datetime import time, date, datetime
from dateutil.relativedelta import relativedelta

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

class EditReservationTime(BaseModel):
    new_start_time: time
    new_end_time:   time

class ReservationForm(BaseModel):
    request_id: int
    request_by: str
    request_at: datetime
    title: str
    propose: str
    room_name: str
    date: date
    start_time: time
    end_time: time
    frequency: Optional[str] = None
    every: Optional[int] = None
class RequestList(BaseModel):
    request_id: int
    request_at: datetime
    title: str
    room_name: str
    propose: str
    date: date
    start_time: time
    end_time: time
    professor_approved: str
    admin_approved: str

    model_config = ConfigDict(from_attributes=True)


def is_room_available(formData: ReservationForm, db: Session = Depends(get_db)):
    reserved_data = db.execute(select(ReservedData).where(
        ReservedData.date == formData.date,
        ReservedData.start_time < formData.end_time,
        ReservedData.end_time > formData.start_time,
        ReservedData.owner != formData.request_by,
    )).scalars().all()

    if reserved_data:
        return False
    return True


@router.post("/request")
def request_preview(
    formData: ReservationForm,
    db: Session = Depends(get_db)
):
    target_room = db.execute(select(RoomData).where(
        RoomData.room_name == formData.room_name)).scalars().first()

    if not target_room:
        raise HTTPException(
            status_code=404,
            detail=f"There is no room: {formData.room_name}"
        )

    delta_map = {
        "daily": relativedelta(days=1),
        "weekly": relativedelta(weeks=1),
        "monthly": relativedelta(months=1),
        "yearly": relativedelta(years=1),
    }

    delta = delta_map.get(formData.frequency, relativedelta(days=0))
    repeat = formData.every if (
        formData.frequency and formData.frequency != "None") else 1
    success = []
    failed = []
    current_date = formData.date

    for _ in range(repeat):
        temp_form = formData.model_copy(update={"date": current_date})
        if is_room_available(temp_form, db):
            success.append(temp_form)
        else:
            failed.append({
                "date": current_date.isoformat(),
                "room": formData.room_name,
                "time": f"{formData.start_time.strftime('%H:%M')} - {formData.end_time.strftime('%H:%M')}"
            })

        current_date += delta

    return {
        "succeeded_requests": success,
        "failed_requests": failed
    }


@router.post("/request_confirm")
def confirm_request(
    requests: list[ReservationForm],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    for req in requests:
        new_request = ReservationRequest(
            request_by=current_user["username"],
            title=req.title,
            propose=req.propose,
            room_name=req.room_name,
            date=req.date,
            start_time=req.start_time,
            end_time=req.end_time,
            professor_approved="Pending",
            admin_approved="Pending"
        )
        db.add(new_request)

    try:
        db.commit()
        return {"status": "Success", "message": f"Send {len(requests)} request(s)"}
    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": str(e)}



@router.post("/edit/{request_id}")
def edit_request(
    request_id: int,
    formData: EditReservationTime,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    statement = select(ReservationRequest).where(
        ReservationRequest.request_id == request_id,
        ReservationRequest.request_by == user["username"],
        ReservationRequest.admin_approved == "Pending"
    )
    request = db.execute(statement).scalars().first()

    if not request:
        raise HTTPException(
            status_code=404, 
            detail="Request not found, already processed, or unauthorized"
        )

    request.start_time = formData.new_start_time
    request.end_time = formData.new_end_time
    request.request_at = datetime.now()

    try:
        db.commit()
        return {"status": "success", "message": "Request updated successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not update request")
    
@router.get('/my_request_list', response_model=list[RequestList])
def get_your_request_list(
    db: Session = Depends(get_db), 
    user: User = Depends(get_current_user),
    filter_by: Optional[str] = Query(None),
):
    statement = select(ReservationRequest).where(ReservationRequest.request_by == user["username"])

    if filter_by == "Pending":
        statement = statement.where(
            and_(
                or_(
                    ReservationRequest.professor_approved == "Pending",
                    ReservationRequest.admin_approved == "Pending"
                ),
                ReservationRequest.professor_approved != "Rejected",
                ReservationRequest.admin_approved != "Rejected"
            )
        )
    elif filter_by == "Approved":
        statement = statement.where(ReservationRequest.admin_approved == "Approved")
    elif filter_by == "Rejected":
        statement = statement.where(
            or_(
                ReservationRequest.professor_approved == "Rejected",
                ReservationRequest.admin_approved == "Rejected"
            )
        )

    result = db.execute(statement.order_by(ReservationRequest.request_at.desc()))
    return result.scalars().all()

@router.delete('/request_delete')
def cancel_request(
    db:Session = Depends(get_db),
    request_id: int = 0
):
    target = (delete(ReservationRequest).where(
        ReservationRequest.request_id == request_id,
        ReservationRequest.admin_approved == "Pending"))
    
    try:
        res = db.execute(target)
        if res.rowcount == 0:
                    raise HTTPException(
                        status_code=404, 
                        detail="Request not found or already processed by admin"
                    )
        db.commit()
        return {"status": "success", "message": "Request delete successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")
    
@router.get("/profile")
def read_user_me(current_user: User = Depends(get_current_user)):
    return current_user
