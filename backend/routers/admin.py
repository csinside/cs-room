from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
from app.db.database import get_db
from app.db.models import ReservationRequest, ReservedData, RoomsData
from datetime import date, time
router = APIRouter(tags=["Admins"], prefix='/admin')


class RequestList(BaseModel):
    request_id: int
    request_by: str
    title: str
    activities: list[str] | None
    propose: str
    date: date
    start_time: time
    end_time: time
    status: str

    model_config = ConfigDict(from_attributes=True)


class AddRoom(BaseModel):
    room_name: str
    capacity: int
    type: str


def clean_up_invalid_request(date: date, st: time, ed: time, room: str, id: int, db: Session = Depends(get_db)):
    overlapping = db.query(ReservationRequest).filter(
        ReservationRequest.date == date,
        ReservationRequest.room_name == room,
        ReservationRequest.request_id != id,
        ReservationRequest.start_time < ed, 
        ReservationRequest.end_time > st,
        ReservationRequest.status == "Pending"  
    )

    count = overlapping.update(
        {"status": "Rejected", "reason" : "Auto rejected due to time overlapping with previous approved request"}, synchronize_session=False)
    db.commit()
    return count


@router.post('/add_room')
def add_room(formData: AddRoom, db: Session = Depends(get_db)):
    if db.query(RoomsData).filter(RoomsData.room_name == formData.room_name).first():
        raise HTTPException(status_code=409, detail="This room already exist")
    new_room = RoomsData(**formData.model_dump())
    db.add(new_room)
    db.commit()
    return {"status": "Success"}


@router.get('/request_list')
def get_request_list(db: Session = Depends(get_db), response_model=list[RequestList]):
    requests = db.query(ReservationRequest).all()
    if not requests:
        return {"message": "No Request"}
    return requests


class AdminAction(BaseModel):
    reason: Optional[str] = None


@router.post('/request_list/{request_id}/{action}')
def request_permit(request_id: int, action: str, data: AdminAction, db: Session = Depends(get_db)):
    request = db.query(ReservationRequest).filter(
        ReservationRequest.request_id == request_id,
        ReservationRequest.status == "Pending").first()
    if not request:
        raise HTTPException(status_code=404, detail="Request Not Found")
    request.status = action

    # Update RoomsData
    if action == "Approved":
        schedule = db.query(ReservedData).filter(
            ReservedData.date == request.date).first()
        st = request.start_time.hour - 6
        ed = request.end_time.hour - 6

        for i in range(st, ed):
            schedule.room_data[request.room_name][i] = True
        flag_modified(schedule, "room_data")
        clean_up_invalid_request(
            request.date, request.start_time, request.end_time, request.room_name, request.request_id, db)
        
    if data.reason:
        request.reason = data.reason

    db.commit()
    return {"status": "success", "message": f"Request {request_id} has been {request.status}"}
