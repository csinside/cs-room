from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi_csrf_protect import CsrfProtect

from sqlalchemy import delete, or_, select, and_, update
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel, ConfigDict

from app.db.models import RoomData, ReservationRequest, User, ReservedData
from app.authentication.users_handler import get_current_user
from app.db.database import get_db
from app.mail import mailService, create_msg, send_email_reject, send_email_new_reservation, EmailModel
from app.config import getAdminList

from datetime import time, date, datetime
from dateutil.relativedelta import relativedelta
from dateutil.rrule import *
from dateutil.parser import *

import calendar
from routers.google_cal import create_event, delete_calendar_events

router = APIRouter(tags=["Reservation"], prefix="/reservation")

"""
Use in for @router.post("/request_preview")
"""


class ReservationForm(BaseModel):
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

    to_professor: str


"""
Use in for @router.post("/request_confirm")
"""


class ReservationConfirm(BaseModel):
    request_at: datetime
    title: str
    propose: str
    room_name: str
    date: date
    start_time: time
    end_time: time
    to_professor: str
    more_details: dict = {}
    """
    more_details = {
        "request_size": int,
        "frequency": str,
        "every": int,
        "condition": str,
        "all_date": date
    }
    """


def is_room_available(formData: ReservationForm, db: Session, user: User = Depends(get_current_user)):
    if user.role.lower() == "admin":
        return True
    statement = select(ReservedData).where(
        ReservedData.date == formData.date,
        ReservedData.room_name == formData.room_name,
        ReservedData.start_time < formData.end_time,
        ReservedData.end_time > formData.start_time
    )

    result = db.execute(statement).scalars().all()
    return len(result) == 0


async def clean_up_overlapping_request(req: ReservationConfirm, db: Session, id: int):
    """
    ADMIN ONLY

    This def replace all request that conflict with admin emergency request
    ex. Room need to be renovate
    """
    overlapping_request_ids = db.execute(
        select(ReservationRequest.request_id)
        .where(
            ReservationRequest.request_id != id,
            ReservationRequest.date == req.date,
            ReservationRequest.room_name == req.room_name,
            ReservationRequest.start_time < req.end_time,
            ReservationRequest.end_time > req.start_time,
            ReservationRequest.admin_approved.in_(["Approved", "Pending"]),
        )
    ).scalars().all()
    if not overlapping_request_ids:
        return {"status": "success", "message": "No conflicts found"}

    try:
        for overlap_id in overlapping_request_ids:
            await delete_calendar_events(overlap_id, db)
        db.execute(
            update(ReservationRequest)
            .where(ReservationRequest.request_id.in_(overlapping_request_ids))
            .values({
                "admin_approved": "Rejected",
                "rejected_reason": f"Emergency Override: Entire series cancelled by Admin. Reason: {req.propose}"
            })
        )
        db.execute(
            delete(ReservedData)
            .where(ReservedData.reserved_id.in_(overlapping_request_ids))
        )

        return {"status": "success", "message": f"Rejected {len(overlapping_request_ids)} full request series."}

    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": str(e)}


def get_room_conflicts(formData: ReservationForm, db: Session):
    statement = select(ReservedData).where(
        ReservedData.date == formData.date,
        ReservedData.room_name == formData.room_name,
        ReservedData.start_time < formData.end_time,
        ReservedData.end_time > formData.start_time
    ).with_for_update(nowait=True)

    conflicts = db.execute(statement).scalars().all()
    return conflicts


@router.post("/request_preview")
async def request_preview(csrf_req: Request, formData: ReservationForm, current_user: User = Depends(get_current_user), csrf_protect: CsrfProtect = Depends(), db: Session = Depends(get_db)):
    """
    Check if request valid and preview it to user.
    If is is_valid user can confirm request
    """
    await csrf_protect.validate_csrf(csrf_req)

    target_room = db.execute(select(RoomData).where(
        RoomData.room_name == formData.room_name)).scalars().first()

    if not target_room:
        raise HTTPException(
            status_code=404,
            detail=f"There is no room: {formData.room_name}"
        )

    """===Data Preparation==="""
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
    params = {'dtstart': current_date, 'until': until}
    freq = DAILY
    date_condition = ""
    if formData.frequency == 'daily':
        date_condition = f"Request from {current_date} to {until}"
    elif formData.frequency == 'weekly':
        params['byweekday'] = [days_map[i-1]
                               for i, val in enumerate(formData.days_of_the_weeks) if val == 1]
        day_name = [calendar.day_name[i-2]
                    for i, val in enumerate(formData.days_of_the_weeks) if val == 1]
        date_condition = f"Select {', '.join(day_name)} of each week"
    elif formData.frequency == 'monthly':
        params['bymonthday'] = [i for i, val in enumerate(
            formData.days_of_the_months) if val == 1]
        date_condition = f"Select day {', '.join(map(str, params['bymonthday']))} of each month"
    else:
        params['bymonth'] = [i for i, val in enumerate(
            formData.months) if val == 1]
        month_names = [calendar.month_name[m] for m in params['bymonth']]
        date_condition = f"Select {', '.join(month_names)} of each year"
        freq = MONTHLY
    """====="""

    d_list = list(rrule(freq, **params))
    success, failed, replaced = [], [], []
    role = current_user.role
    more_details = {
        "request_size": len(d_list),
        "frequency": formData.frequency,
        "every": formData.every,
        "condition": date_condition,
        "all_date": [d.strftime("%Y-%m-%d") for d in d_list]
    }

    for d in d_list:
        temp_form = formData.model_copy(update={"date": d})

        conflicts = get_room_conflicts(temp_form, db)

        if not conflicts:
            success.append({
                "request_at": datetime.now(),
                "title": temp_form.title,
                "propose": temp_form.propose,
                "room_name": temp_form.room_name,
                "date": temp_form.date,
                "start_time": temp_form.start_time,
                "end_time": temp_form.end_time,
                "to_professor": temp_form.to_professor,
                "more_details": more_details
            })
        else:
            if role == "admin":
                success.append({
                    "request_at": datetime.now(),
                    "title": temp_form.title,
                    "propose": temp_form.propose,
                    "room_name": temp_form.room_name,
                    "date": temp_form.date,
                    "start_time": temp_form.start_time,
                    "end_time": temp_form.end_time,
                    "to_professor": temp_form.to_professor,
                    "more_details": more_details
                })
                for c in conflicts:
                    replaced.append({
                        "title": c.title,
                        "replaced_date": d,
                        "owner": c.owner,
                        "time": f"{c.start_time.strftime('%H:%M')} - {c.end_time.strftime('%H:%M')}",
                        "original_purpose": c.propose
                    })
            else:
                failed.append(d)
    return {
        # All request is valid for admin
        "is_valid": True if role == "admin" else (len(failed) == 0),
        "succeeded_requests": success[0] if success else [],
        "failed_requests": failed,
        "replaced_requests": replaced  # For admin to see what they will replace
    }


@router.post("/request_confirm")
async def confirm_request(
        csrf_req: Request,
        requests: ReservationConfirm,
        current_user: User = Depends(get_current_user),
        csrf_protect: CsrfProtect = Depends(),
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user)):
    try:
        await csrf_protect.validate_csrf(csrf_req)
        role = user.role.lower()
        if role == "admin":
            db.execute(select(RoomData).where(RoomData.room_name == requests.room_name).with_for_update(nowait=True))

        if role == "admin":
            p_status, a_status = "Approved", "Approved"
        elif role == "professor":
            p_status, a_status = "Approved", "Pending"
        else:
            p_status, a_status = "Pending", "Pending"

        is_multiple_request = requests.more_details["request_size"] != 1
        
        if is_multiple_request and "all_date" in requests.more_details:
            date_list = requests.more_details["all_date"]
        else:
            date_list = [requests.date.strftime("%Y-%m-%d") if not isinstance(requests.date, str) else requests.date]
        if user.role.lower() != "admin": 
            conflict_check = select(ReservedData).where(
                ReservedData.room_name == requests.room_name,
                ReservedData.date.in_(date_list),
                ReservedData.start_time < requests.end_time,
                ReservedData.end_time > requests.start_time
            )
            existing_reservation = db.execute(conflict_check).scalars().first()
            
            if existing_reservation:
                raise HTTPException(
                    status_code=409, 
                    detail="This room was just reserved by another user for this time slot. Please choose another time."
                )

        new_request = ReservationRequest(
            request_by=current_user.cmu_email,
            request_at=requests.request_at,
            is_multiple_request=is_multiple_request,
            multiple_request_details=requests.more_details if is_multiple_request else {},
            title=requests.title,
            propose=requests.propose,
            room_name=requests.room_name,
            date=requests.date,
            start_time=requests.start_time,
            end_time=requests.end_time,
            professor_approved=p_status,
            admin_approved=a_status,
            rejected_reason="",
            to_professor=requests.to_professor
        )

        db.add(new_request)
        db.flush()
        if role == "admin":
            await clean_up_overlapping_request(requests, db, new_request.request_id)
            for date_str in requests.more_details.get("all_date", [requests.date.strftime("%Y-%m-%d")]):
                db.add(ReservedData(
                    reserved_id=new_request.request_id,
                    owner=user.cmu_email,
                    date=date_str,
                    room_name=requests.room_name,
                    start_time=requests.start_time,
                    end_time=requests.end_time,
                    propose=requests.propose,
                    title=requests.title,
                ))
                db.flush()
            await create_event(new_request.request_id, db)

        elif role == "user":
            detail_str = f"<li>Room: {requests.room_name} | Date: {requests.date}</li><li>By: {user.cmu_email}</li><li>Title: {requests.title}</li><li>Purpose: {requests.propose}</li>"
            await send_email_new_reservation(EmailModel(addresses=[requests.to_professor]), detail_str)

        elif role == "professor":
            detail_str = f"<li>Room: {requests.room_name} | Date: {requests.date}</li><li>By: {user.cmu_email}</li><li>Title: {requests.title}</li><li>Purpose: {requests.propose}</li>"
            await send_email_new_reservation(EmailModel(addresses=getAdminList()), detail_str)
        
        db.commit()
        return {"status": "Success", "message": f"Send {requests.more_details['request_size']} request(s)"}
    except Exception as e:
        db.rollback()
        # return {"status": "failed", "message": str(e)}
        raise HTTPException(status_code=500, detail=str(e))
