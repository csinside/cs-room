from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import UserRequest, ReservedData, RoomData
from datetime import date, time
router = APIRouter(tags=["Admins"], prefix='/admin')


class RequestList(BaseModel):
    request_id: int
    request_by: str
    title: str
    propose: str
    date: date
    start_time: time
    end_time: time
    professor_approved: str
    admin_approved: str

    model_config = ConfigDict(from_attributes=True)


class AddRoom(BaseModel):
    room_name: str
    capacity: int
    type: str


class AdminAction(BaseModel):
    reason: Optional[str] = None


def clean_up_invalid_request(date: date, st: time, ed: time, room: str, id: int, db: Session = Depends(get_db)):
    overlapping = db.query(UserRequest).filter(
        UserRequest.date == date,
        UserRequest.room_name == room,
        UserRequest.request_id != id,
        UserRequest.start_time < ed,
        UserRequest.end_time > st,
        UserRequest.admin_approved == "Pending"
    )

    count = overlapping.update(
        {"admin_approved": "Rejected", "reason": "Auto rejected due to time overlapping with previous approved request"}, synchronize_session=False)
    db.commit()
    return count


@router.post('/add_room')
def add_room(formData: AddRoom, db: Session = Depends(get_db)):
    if db.query(RoomData).filter(RoomData.room_name == formData.room_name).first():
        raise HTTPException(status_code=409, detail="This room already exist")
    new_room = RoomData(**formData.model_dump())
    db.add(new_room)
    db.commit()
    return {"status": "Success"}

@router.post('/approved/{request_id}/{action}')
def request_permit(request_id: int, action: str, data: AdminAction, db: Session = Depends(get_db)):
    request = db.query(UserRequest).filter(
        UserRequest.request_id == request_id,
        UserRequest.professor_approved == "Approved",
        UserRequest.admin_approved == "Pending").first()
    if not request:
        raise HTTPException(status_code=404, detail="Request Not Found")
    request.admin_approved = action

    # Update ReservedData
    if action == "Approved":
        new_date = ReservedData(
            owner=request.request_by,
            date=request.date,
            room_name=request.room_name,
            start_time=request.start_time,
            end_time=request.end_time,
            propose=request.propose
        )
        
        db.add(new_date)

        clean_up_invalid_request(
            date=request.date,
            st=request.start_time,
            ed=request.end_time,
            room=request.room_name,
            id=request.request_id,
            db=db
        )

    if data.reason:
        request.reason = data.reason

    db.commit()
    return {"status": "success", "message": f"Request {request_id} has been {request.admin_approved}"}

@router.get('/request_list')
def get_request_list(db: Session = Depends(get_db), response_model=list[RequestList]):
    requests = db.query(UserRequest).filter(
        UserRequest.professor_approved == "Approved").all()
    if not requests:
        return {"message": "No Request"}
    return requests