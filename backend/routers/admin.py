from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import UserRequest, ReservedData, RoomData, User
from datetime import date, time
from app.authentication.users_handler import get_current_user


def admin_only(current_user: User = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission. Admin only."
        )
    return current_user


router = APIRouter(tags=["Admins"], prefix='/admin',
                   dependencies=[Depends(admin_only)])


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


class RoomDataForm(BaseModel):
    room_name: str
    capacity: int
    type: str
    description: str


class AdminCommentForm(BaseModel):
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
    try:
        db.commit()
        db.refresh(overlapping)
    except Exception as e:
        return str(e)
    return count


@router.post('/add_room')
def add_room(formData: RoomDataForm, db: Session = Depends(get_db)):
    if db.query(RoomData).filter(RoomData.room_name == formData.room_name).first():
        raise HTTPException(status_code=409, detail="This room already exist")
    new_room = RoomData(**formData.model_dump())
    try:
        db.add(new_room)
        db.commit()
        return {"status": "Success"}
    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": str(e)}


@router.post('/approved')
def request_permit(request_id: int, action: str, data: AdminCommentForm, db: Session = Depends(get_db)):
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

    try:
        db.commit()
        db.refresh(request)
        return {"status": "success", "message": f"Request {request_id} has been {request.admin_approved}"}
    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": str(e)}


@router.post('/edit/{room_name}')
def edit_room(room_name: str, formData: RoomDataForm, db: Session = Depends(get_db)):
    room = db.query(RoomData).filter(
        room_name == RoomData.room_name).first()
    if not room:
        return {"status": "failed", "message": "No Room Found"}
    room.room_name = formData.room_name
    room.capacity = formData.capacity
    room.type = formData.room_name
    room.description = formData.description

    try:
        db.commit()
        db.refresh(room)
        return {"status": "success", "message": f"Room {room_name} updated"}
    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": str(e)}


@router.delete('/room_to_delete')
def delete_room(room_name: str, db: Session = Depends(get_db)):
    room = db.query(RoomData).filter(RoomData.room_name == room_name).first()

    if not room:
        return {"status": "failed", "message": "Room not found"}

    try:
        db.delete(room)
        db.commit()
        return {"status": "success", "message": f"Room {room_name} deleted successfully"}
    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": str(e)}


@router.get('/request_list')
def get_request_list(db: Session = Depends(get_db), response_model=list[RequestList]):
    requests = db.query(UserRequest).filter(
        UserRequest.professor_approved == "Approved").all()
    if not requests:
        return {"message": "No Request"}
    return requests
