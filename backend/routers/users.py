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
from dateutil.rrule import *
from dateutil.parser import *
import calendar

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

    days_of_the_weeks: Optional[list[int]] = None
    days_of_the_months: Optional[list[int]] = None
    months: Optional[list[int]] = None


class ReservationConfirm(BaseModel):
    request_at: datetime
    title: str
    propose: str
    room_name: str
    date: date
    start_time: time
    end_time: time
    more_details: dict = {}


class RequestList(BaseModel):
    request_id: int
    request_at: datetime
    is_multiple_request : bool
    multiple_request_details: dict = {}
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

    repeat = formData.every if (
        formData.frequency and formData.frequency != "None") else 1

    delta_map = {
        "daily": relativedelta(days=repeat-1),
        "weekly": relativedelta(weeks=repeat),
        "monthly": relativedelta(months=repeat),
        "yearly": relativedelta(years=repeat),
    }

    delta = delta_map.get(formData.frequency.lower(), relativedelta(days=0))
    days_map = [SU, MO, TU, WE, TH, FR, SA]
    current_date = formData.date
    until = current_date + delta
    
    print(delta)

    params = {'dtstart': current_date, 'until': until}
    freq = DAILY
    date_condition = ""
    
    print(until)

    if formData.frequency == 'daily':
        date_condition = f"Request from {current_date} to {until}"
        
    elif formData.frequency == 'weekly':
        params['byweekday'] = [days_map[i-1] for i, val in enumerate(formData.days_of_the_weeks) if val == 1]
        day_name = [calendar.day_name[i-2] for i, val in enumerate(formData.days_of_the_weeks) if val == 1]
        date_condition = f"Select {', '.join(day_name)} of each week"
        
    elif formData.frequency == 'monthly':
        params['bymonthday'] = [i for i, val in enumerate(formData.days_of_the_months) if val == 1]
        date_condition = f"Select day {', '.join(map(str, params['bymonthday']))} of each month"
        
    else:
        params['bymonth'] = [i for i, val in enumerate(formData.months) if val == 1]
        month_names = [calendar.month_name[m] for m in params['bymonth']]
        date_condition = f"Select {', '.join(month_names)} of each year"
        freq = MONTHLY

    d_list = list(rrule(freq, **params))
    more_details = {
        "request_size": len(d_list),
        "frequency": formData.frequency,
        "every": formData.every,
        "condition": date_condition,
        "all_date" : [d.strftime("%Y-%m-%d") for d in d_list]
    }
    is_valid = True
    success = []
    failed = []
    
    for d in d_list:
        temp_form = formData.model_copy(update={"date": d})
        if is_room_available(temp_form, db):
            success.append({
                "request_at": temp_form.request_at,
                "title": temp_form.title,
                "propose": temp_form.propose,
                "room_name": temp_form.room_name,
                "date": temp_form.date,
                "start_time": temp_form.start_time,
                "end_time": temp_form.end_time,
                "more_details": more_details
            })
        else:
            is_valid = False
            failed.append({
                "date": temp_form.date,
                "room": temp_form.room_name,
                "time": f"{temp_form.start_time.strftime('%H:%M')} - {temp_form.end_time.strftime('%H:%M')}"
            })

    return {
        "is_valid": is_valid,
        "succeeded_requests": success[0] if success else [],
        "failed_requests": failed
    }


@router.post("/request_confirm")
def confirm_request(
    requests: ReservationConfirm,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    is_multiple_request = requests.more_details["request_size"] != 1
    new_request = ReservationRequest(
        request_by=current_user["username"],
        request_at=requests.request_at,
        is_multiple_request=is_multiple_request,
        multiple_request_details=requests.more_details if is_multiple_request else {},
        title=requests.title,
        propose=requests.propose,
        room_name=requests.room_name,
        date=requests.date,
        start_time=requests.start_time,
        end_time=requests.end_time,
        professor_approved="Pending",
        admin_approved="Pending"
    )
    db.add(new_request)

    try:
        db.commit()
        return {"status": "Success", "message": f"Send {requests.more_details["request_size"]} request(s)"}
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
    statement = select(ReservationRequest).where(
        ReservationRequest.request_by == user["username"])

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
        statement = statement.where(
            ReservationRequest.admin_approved == "Approved")
    elif filter_by == "Rejected":
        statement = statement.where(
            or_(
                ReservationRequest.professor_approved == "Rejected",
                ReservationRequest.admin_approved == "Rejected"
            )
        )

    result = db.execute(statement.order_by(
        ReservationRequest.request_at.desc()))
    return result.scalars().all()


@router.delete('/request_delete')
def cancel_request(
    db: Session = Depends(get_db),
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
