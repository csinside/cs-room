from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi_csrf_protect import CsrfProtect

from sqlalchemy import delete, func, or_, select, and_
from sqlalchemy.orm import Session

from typing import Optional
from pydantic import BaseModel, ConfigDict

from app.db.models import ReservedData, ReservationRequest, RoomData, User
from app.authentication.users_handler import get_current_user
from app.db.database import get_db

from datetime import time, date, datetime
from dateutil.rrule import *
from dateutil.parser import *
from routers.google_cal import delete_calendar_events

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

class EditReservationTime(BaseModel):
    new_start_time: time
    new_end_time:   time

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
    rejected_reason: str
    to_professor: str

    model_config = ConfigDict(from_attributes=True)

@router.post("/edit/{request_id}")
async def edit_request(
    request: Request,
    request_id: int,
    formData: EditReservationTime,
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    await csrf_protect.validate_csrf(request)
    statement = select(ReservationRequest).where(
        ReservationRequest.request_id == request_id,
        ReservationRequest.request_by == user.cmu_email,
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
        ReservationRequest.request_by == user.cmu_email)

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
async def cancel_request(request: Request, csrf_protect: CsrfProtect = Depends(), db: Session = Depends(get_db), request_id: int = Query(...)):
    await csrf_protect.validate_csrf(request)
    await delete_calendar_events(request_id, db)
    
    delete_request = delete(ReservationRequest).where(
        ReservationRequest.request_id == request_id,
        func.lower(ReservationRequest.admin_approved).in_(["pending", "approved"]))

    delete_reserved = delete(ReservedData).where(ReservedData.reserved_id == request_id)

    try:
        confirm_delete = db.execute(delete_request)
        db.execute(delete_reserved)
        if confirm_delete.rowcount == 0:
            raise HTTPException(status_code=404,detail="Request not found or already processed by admin")
        db.commit()
        return {"status": "success", "message": "Request delete successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.get("/profile")
def read_user_me(current_user: User = Depends(get_current_user)):
    return {"username" : current_user.email, "role" : current_user.role, "cmu_email": current_user.cmu_email}

@router.get("/get_calendar_id")
def read_user_me(current_user: User = Depends(get_current_user)):
    return current_user.google_calendar_id


professor_list = {
    "ratsameetip.w@cmu.ac.th": "Assistant Professor Dr. Ratsameetip Wita",
    "jakramate.b@cmu.ac.th": "Associate Professor Dr. Jakramate Bootkrajang",
    "prakarn.u@cmu.ac.th": "Assistant Professor Dr. Prakarn Unachak",
    "sutasinee.th@cmu.ac.th": "Dr. Sutasinee Thovuttikul",
    "thapanapong.r@cmu.ac.th": "Assistant Professor Dr. Thapanapong Rukkanchanunt",
    "rattasit.s@cmu.ac.th": "Associate Professor Dr. Rattasit Sukhahuta",
    "ekkarat.boonchieng@cmu.ac.th": "Associate Professor Dr. Ekkarat Boonchieng",
    "dussadee.p@cmu.ac.th": "Assistant Professor Dr. Dussadee Praserttitipong",
    "suphakit.a@cmu.ac.th": "Assistant Professor Dr. Suphakit Awiphan",
    "kornprom.pikul@cmu.ac.th": "Assistant Professor Dr. Kornprom Pikulkaew",
    "jakarin.c@cmu.ac.th": "Assistant Professor Dr. Jakarin Chawachat",
    "worawut.s@cmu.ac.th": "Dr. Worawut Srisukkham",
    "papangkorn.i@cmu.ac.th": "Assistant Professor Dr. Papangkorn Inkeaw",
    "jeerayut.c@cmu.ac.th": "Associate Professor Dr. Jeerayut Chaijaruwanich",
    "chumphol.b@cmu.ac.th": "Associate Professor Dr. Chumphol Bunkhumpornpat",
    "varin.ch@cmu.ac.th": "Associate Professor Dr. Varin Chouvatut",
    "wattana.jinda@cmu.ac.th": "Associate Professor Dr. Wattana Jindaluang",
    "wijak.s@cmu.ac.th": "Assistant Professor Dr. Wijak Srisujjalertwaja",
    "samerkae.s@cmu.ac.th": "Assistant Professor Dr. Samerkae Somhom",
    "areerat.t@cmu.ac.th": "Assistant Professor Dr. Areerat Trongratsameethong",
    "matinee.k@cmu.ac.th": "Assistant Professor Dr. Matinee Kiewkanya",
    "prapaporn.techaang@cmu.ac.th": "Assistant Professor Dr. Prapaporn Techa-Angkoon",
    "khukrit.o@cmu.ac.th": "Assistant Professor Dr. Khukrit Osathanunkul",
    "wassana.n@cmu.ac.th": "Assistant Professor Wassana Naiyapo",
    "benjamas.p@cmu.ac.th": "Assistant Professor Benjamas Panyangam",
    "noparut.v@cmu.ac.th": "Dr. Noparut Vanitchanant",
    "kamonphop.s@cmu.ac.th": "Dr. Kamonphop Srisopha",
    "jankit@cmu.ac.th": "Dr. Kittipitch Kuptavanich",
    "sitthichoke.s@cmu.ac.th": "Dr. Sitthichoke Subpaiboonkit",
    "atithep_thepkit@cmu.ac.th":"Dr. Atitape Charoenpornwattana",
}

@router.get("/get_active_professor")
def get_active_professor(db: Session = Depends(get_db)):
    get_professors_list = db.execute(select(User).where(
        User.role == "professor"
    )).scalars().all()
    response = {}
    for p in get_professors_list:   
        if p.cmu_email in professor_list:
            response[p.cmu_email] = professor_list[p.cmu_email]
    return response
