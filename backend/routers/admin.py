from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import ReservationRequest, ReservedData, RoomData, User
from datetime import date, time, datetime
from app.authentication.users_handler import get_current_user
from dateutil.relativedelta import relativedelta

def admin_only(current_user: User = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission. Admin only."
        )
    return current_user

router = APIRouter(tags=["Admins"], prefix='/admin',dependencies=[Depends(admin_only)])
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
    admin_approved: str

    model_config = ConfigDict(from_attributes=True)


class RoomDataForm(BaseModel):
    room_name: str
    capacity: int
    type: str
    description: str


class AdminCommentForm(BaseModel):
    reason: Optional[str] = None


class ReservationForm(BaseModel):
    request_id: int
    request_by: str
    title: str
    propose: str
    room_name: str
    date: date
    start_time: time
    end_time: time
    frequency: str = None
    every: int | None


def clean_up_overlapping_request(req: ReservationForm, db: Session):
    target_statuses = ["Approved", "Pending"]

    overlapping_query = (update(ReservationRequest).where(
        ReservationRequest.date == req.date,
        ReservationRequest.room_name == req.room_name,
        ReservationRequest.request_id != req.request_by,
        ReservationRequest.start_time < req.end_time,
        ReservationRequest.end_time > req.start_time,
        ReservationRequest.admin_approved.in_(target_statuses)
    )).values({
        "admin_approved": "Rejected",
        "rejected_reason": f"Emergency: Room no longer available. Reason: {req.propose}"
    }).execution_options(synchronize_session=False)

    overlapping_reserved_data = (delete(ReservedData).where(
        ReservedData.date == req.date,
        ReservedData.room_name == req.room_name,
        ReservedData.start_time < req.end_time,
        ReservedData.end_time > req.start_time,
    ))

    try:
        db.execute(overlapping_query)
        res = db.execute(overlapping_reserved_data)
        db.commit()
        return {
            "status": "success",
            "message": f"Emergency cleanup successful. {res.rowcount} request(s) were rejected."
        }   
    except Exception as e:
        db.rollback()
        return {"status": "error", "message": f"Database error: {str(e)}"}


def clean_up_invalid_request(date: date, st: time, ed: time, room: str, id: int, db: Session = Depends(get_db)):
    stmt = (update(ReservationRequest).where(
            ReservationRequest.date == date,
            ReservationRequest.room_name == room,
            ReservationRequest.request_id != id,
            ReservationRequest.start_time < ed,
            ReservationRequest.end_time > st,
            func.lower(ReservationRequest.admin_approved) == "pending"
        )
        .values({
            "admin_approved": "Rejected", 
            "rejected_reason": "Auto rejected due to time overlapping with previous approved request"
        }).execution_options(synchronize_session=False)
    )

    try:
        db.execute(stmt)
        db.commit()
    except Exception as e:
        return str(e)


@router.post('/add_room')
def add_room(formData: RoomDataForm, db: Session = Depends(get_db)):
    existing_room = db.execute(
        select(RoomData).where(func.lower(RoomData.room_name) == formData.room_name.lower())
    ).scalars().first()
    
    if existing_room:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail=f"Room '{formData.room_name.upper()}' already exists."
        )

    formData.room_name.upper()
    new_room = RoomData(**formData.model_dump())
    
    try:
        db.add(new_room)
        db.commit()
        db.refresh(new_room) 
        return {
            "status": "Success", 
            "message": f"Room {new_room.room_name} created successfully",
            }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.post('/approved')
def request_permit(request_id: list[int], action: str, comment: AdminCommentForm, db: Session = Depends(get_db)):
    statement = select(ReservationRequest).where(
        ReservationRequest.request_id.in_(request_id),
        func.lower(ReservationRequest.professor_approved )== "approved",
        func.lower(ReservationRequest.admin_approved) == "pending"
    )
    request = db.execute(statement).scalars().all()
    if not request:
        return {"status" : "failed", "message" : f"No request ID: {request_id}"}
    request = request[0]
    if action.lower() == "approved":
        request.admin_approved = action.capitalize()
        for date in request.multiple_request_details["all_date"]:
            db.add(ReservedData(
                owner=request.request_by,
                date=date,
                room_name=request.room_name,
                start_time=request.start_time,
                end_time=request.end_time,
                propose=request.propose
            ))
            clean_up_invalid_request(
                date=request.date,
                st=request.start_time,
                ed=request.end_time,
                room=request.room_name,
                id=request.request_id,
                db=db
            )
        try:
            db.commit()
            return {"status": "success", "message": f"{action} {request_id} request(s)"}
        except Exception as e:
            db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")
    else:
        rejected = db.execute(update(ReservationRequest).where(ReservationRequest.request_id.in_(request_id)).values({
                "rejected_reason" : f"{comment.reason}",
                "admin_approved" : action.capitalize()
            }).execution_options(synchronize_session=False))
        
        try:
            db.commit()
            return {"status": "success", "message": f"{action} {rejected.rowcount} request(s)"}
        except Exception as e:
            db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")

@router.post('/edit/{room_name}')
def edit_room(
    room_name: str, 
    formData: RoomDataForm, 
    db: Session = Depends(get_db)
):
    statement = select(RoomData).where(RoomData.room_name == room_name)
    room = db.execute(statement).scalars().first()
    
    if not room:
        return {"status": "failed", "message": "No Room Found"}

    room.room_name = formData.room_name
    room.capacity = formData.capacity
    room.type = formData.type 
    room.description = formData.description

    try:
        db.commit()
        return {"status": "success", "message": "Room updated"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.post("/reservation/request")
def admin_request_preview(formData: ReservationForm, db: Session = Depends(get_db)):
    delta_map = {
        "daily": relativedelta(days=1),
        "weekly": relativedelta(weeks=1),
        "monthly": relativedelta(months=1),
        "yearly": relativedelta(years=1)
    }
    
    delta = delta_map.get(formData.frequency, relativedelta(days=0))
    repeat = formData.every if (formData.frequency and formData.frequency != "None") else 1
    to_be_created = []
    to_be_overridden = []
    failed_to_be_created = [] #
    current_date = formData.date 
    
    for _ in range(repeat):
        conflicts = db.execute(select(ReservationRequest).where(
            ReservationRequest.date == current_date,
            ReservationRequest.room_name == formData.room_name,
            ReservationRequest.admin_approved.in_(["Pending", "Approved"]),
            ReservationRequest.start_time < formData.end_time,
            ReservationRequest.end_time > formData.start_time
        )).scalars().all()
        
        admin_conflict = next((c for c in conflicts if "[BY ADMIN]" in c.title), None)
        temp_data = formData.model_dump()
        temp_data["date"] = current_date

        if admin_conflict:
            failed_to_be_created.append({
                "date": current_date,
                "room_name": formData.room_name,
                "reason": f"Conflict with another Admin: {admin_conflict.request_by}",
                "conflicting_title": admin_conflict.title
            })
        else:
            to_be_created.append(temp_data)
            for c in conflicts:
                to_be_overridden.append({
                    "date": current_date.strftime("%d-%m-%Y"),
                    "target_user": c.request_by,
                    "target_title": c.title,
                    "target_propose": c.propose,
                    "target_start_time": c.start_time,
                    "target_end_time": c.end_time,
                    "status": c.admin_approved
                })

        current_date += delta

    return {
        "to_be_created": to_be_created,
        "conflicts_to_reject": to_be_overridden,
        "failed_to_be_created": failed_to_be_created
    }

@router.post("/reservation/confirm")
def admin_confirm_request(
    requests: list[ReservationForm],
    current_admin: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        for req in requests:
            new_admin_req = ReservationRequest(
                request_by=current_admin["username"], 
                title=f"[BY ADMIN] {req.title}",
                propose=req.propose,
                room_name=req.room_name,
                date=req.date,
                start_time=req.start_time,
                end_time=req.end_time,
                professor_approved="Approved",
                admin_approved="Approved",
                rejected_reason=""
            )
            db.add(new_admin_req)
            db.flush() 

            clean_up_form = req.model_copy(update={"request_by": str(new_admin_req.request_id)})
            clean_up_overlapping_request(clean_up_form, db)

            db.add(ReservedData(
                owner=new_admin_req.request_by,
                date=req.date,
                room_name=req.room_name,
                start_time=req.start_time,
                end_time=req.end_time,
                propose=req.propose
            ))

        db.commit()
        return {"status": "Success", "message": "Successfully created Reservation"}

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.delete('/{room_name}')
def delete_room(
    room_name: str,
    db: Session = Depends(get_db)
):
    check_stmt = select(ReservationRequest).where(
        ReservationRequest.room_name == room_name)
    existing_request = db.execute(check_stmt).scalars().first()

    if existing_request:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete room because it has existing reservation requests."
        )

    statement = select(RoomData).where(RoomData.room_name == room_name)
    room = db.execute(statement).scalar_one_or_none()

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    try:
        db.delete(room)
        db.commit()
        return {"status": "success", "message": f"Room {room_name} and its associated data deleted"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.get('/request_list', response_model=list[RequestList])
def get_admin_request_list(filter_by: Optional[str] = None, db: Session = Depends(get_db)):
    query = select(ReservationRequest).where(ReservationRequest.professor_approved == "Approved")
    if filter_by:
        query = query.where(ReservationRequest.admin_approved == filter_by)
    statement = query.order_by(ReservationRequest.request_at.desc())
    result = db.execute(statement)
    requests = result.scalars().all()
    return requests