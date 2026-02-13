from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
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


router = APIRouter(tags=["Admins"], prefix='/admin',
                   dependencies=[Depends(admin_only)])


class RequestList(BaseModel):
    request_id: int
    request_by: str
    request_at: datetime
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

    overlapping_query = db.execute(select(ReservationRequest).where(
        ReservationRequest.date == req.date,
        ReservationRequest.room_name == req.room_name,
        ReservationRequest.request_id != req.request_by,
        ReservationRequest.start_time < req.end_time,
        ReservationRequest.end_time > req.start_time,
        ReservationRequest.admin_approved.in_(target_statuses)
    )).scalars().all()

    try:
        count = overlapping_query.update(
            {
                "admin_approved": "Rejected",
                "rejected_reason": f"Emergency: Room no longer available. Reason: {req.propose}"
            },
            synchronize_session=False
        )
        db.commit()
    except Exception as e:
        db.rollback()
        return {"status": "error", "message": f"Database error: {str(e)}"}

    if count == 0:
        return {"status": "success", "message": "No active overlapping requests found."}

    return {
        "status": "success",
        "message": f"Emergency cleanup successful. {count} request(s) were rejected."
    }


def clean_up_invalid_request(date: date, st: time, ed: time, room: str, id: int, db: Session = Depends(get_db)):
    overlapping = db.execute(select(ReservationRequest).where(
        ReservationRequest.date == date,
        ReservationRequest.room_name == room,
        ReservationRequest.request_id != id,
        ReservationRequest.start_time < ed,
        ReservationRequest.end_time > st,
        ReservationRequest.admin_approved == "Pending"
    )).scalars().all()

    count = overlapping.update(
        {"admin_approved": "Rejected", "rejected_reason": "Auto rejected due to time overlapping with previous approved request"}, synchronize_session=False)
    try:
        db.commit()
        db.refresh(overlapping)
    except Exception as e:
        return str(e)
    return count


from sqlalchemy import select, func

@router.post('/add_room')
def add_room(formData: RoomDataForm, db: Session = Depends(get_db)):
    existing_room = db.execute(
        select(RoomData).where(func.lower(RoomData.room_name) == formData.room_name.lower())
    ).scalars().first()
    
    if existing_room:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail=f"Room '{formData.room_name}' already exists."
        )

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
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Could not create room due to a database error."
        )


@router.post('/approved')
def request_permit(request_id: list[int], action: str, comment: AdminCommentForm, db: Session = Depends(get_db)):
    statement = select(ReservationRequest).where(
        ReservationRequest.request_id.in_(request_id),
        ReservationRequest.professor_approved == "Approved",
        ReservationRequest.admin_approved == "Pending"
    )
    requests = db.execute(statement).scalars().all()

    success_ids = []
    for request in requests:
        request.admin_approved = action
        if comment.reason:
            request.rejected_reason = comment.reason

        if action == "Approved":
            # Add to finalized ReservedData table
            db.add(ReservedData(
                owner=request.request_by,
                date=request.date,
                room_name=request.room_name,
                start_time=request.start_time,
                end_time=request.end_time,
                propose=request.propose
            ))
            success_ids.append(request.request_id)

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
        return {"status": "success", "message": f"Processed {len(success_ids)} approvals."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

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
        return {"status": "success", "message": f"Room updated to {formData.room_name}"}
    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": "Could not update room. Name might already be taken."}


@router.post("/reservation/request")
def admin_request_preview(formData: ReservationForm, db: Session = Depends(get_db)):
    
    delta_map = {
        "daily": relativedelta(days=1),
        "weekly": relativedelta(weeks=1),
        "monthly": relativedelta(months=1),
        "yearly": relativedelta(years=1)
    }
    delta = delta_map.get(formData.frequency, relativedelta(days=0))
    repeat = formData.every if formData.frequency and formData.frequency != "None" else 1

    to_be_created = []
    to_be_overridden = []

    for _ in range(repeat):
        conflict_stmt = select(ReservationRequest).where(
            ReservationRequest.date == current_date,
            ReservationRequest.room_name == formData.room_name,
            ReservationRequest.admin_approved.in_(["Pending", "Approved"]),
            ReservationRequest.start_time < formData.end_time,
            ReservationRequest.end_time > formData.start_time
        )
        conflicts = db.execute(conflict_stmt).scalars().all()
        temp_data = formData.model_dump()
        to_be_created.append(temp_data)

        for c in conflicts:
            to_be_overridden.append({
                "target_user": c.request_by,
                "target_title": c.title,
                "status": c.admin_approved
            })

        current_date += delta

    return {
        "to_be_created": to_be_created,
        "conflicts_to_reject": to_be_overridden
    }

@router.post("/reservation/confirm")
def admin_confirm_request(
    requests: list[ReservationForm],
    current_admin: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        for req in requests:
            # 1. 2.0 Syntax: Check if another admin already approved this slot
            admin_conflict_stmt = select(ReservationRequest).where(
                ReservationRequest.date == req.date,
                ReservationRequest.room_name == req.room_name,
                ReservationRequest.admin_approved == "Approved",
                ReservationRequest.start_time < req.end_time,
                ReservationRequest.end_time > req.start_time
            )
            admin_conflict = db.execute(admin_conflict_stmt).scalars().first()

            if admin_conflict:
                db.rollback()
                return {"status": "failed", "message": f"Conflict with another Admin override on {req.date}"}

            new_admin_req = ReservationRequest(
                request_by=current_admin.username, 
                title=f"[ADMIN OVERRIDE] {req.title}",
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
        return {"status": "Success", "message": f"Admin override complete for {len(requests)} dates."}

    except Exception as e:
        db.rollback()
        return {"status": "failed", "message": str(e)}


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
def get_request_list(db: Session = Depends(get_db)):
    statement = (
        select(ReservationRequest)
        .where(ReservationRequest.professor_approved == "Approved")
        .order_by(ReservationRequest.request_at.desc())
    )
    result = db.execute(statement)
    requests = result.scalars().all()

    if not requests:
        return []
        
    return requests