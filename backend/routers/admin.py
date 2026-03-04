from typing import List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import and_, delete, func, or_, select, update
from sqlalchemy.orm import Session
from datetime import date, time, datetime

from supabase import Client, create_client
from routers.google_cal import create_google_cal_id, create_event, EventFormData, delete_calendar_events, get_calendar_service

from app.db.database import get_db
from app.db.models import ReservationRequest, ReservedData, RoomData, RoomImage, User
from app.mail import mailService,create_msg
from app.mail import mailService, create_msg, EmailModel, send_email_unapproved, send_email_approved, send_email_reject
from app.authentication.users_handler import get_current_user
import supabase
from app.config import settings

def admin_only(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission. Admin only."
        )
    return current_user

supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
router = APIRouter(tags=["Admins"], prefix='/admin',
                   dependencies=[Depends(admin_only)])


class RequestList(BaseModel):
    request_id: int
    request_at: datetime
    request_by: str
    is_multiple_request: bool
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


"""Auto reject request that invalid due to previous approved request"""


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
def add_room(
    formData: RoomDataForm,
    db: Session = Depends(get_db)
):

    existing_room = db.execute(
        select(RoomData).where(func.lower(RoomData.room_name)
               == formData.room_name.lower())
    ).scalars().first()

    if existing_room:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Room '{formData.room_name.upper()}' already exists."
        )

    formData.room_name = formData.room_name.upper()
    
    google_cal_id = create_google_cal_id(formData.room_name)
    
    new_room = RoomData(**formData.model_dump())
    new_room.google_calendar_id = google_cal_id 
    try:
        db.add(new_room)
        db.commit()
        db.refresh(new_room)
        return {
            "status": "Success",
            "message": f"Room {new_room.room_name} and calendar created successfully",
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")

@router.post('/approved')
async def request_permit(
    request_id: list[int],
    action: str, comment: AdminCommentForm,
    db: Session = Depends(get_db)
):

    statement = select(ReservationRequest).where(ReservationRequest.request_id.in_(request_id))
    request = db.execute(statement).scalars().all()
    if not request:
        return {"status": "failed", "message": f"No request ID: {request_id}"}
    request = request[0]
    date_list = request.multiple_request_details.get(
        "all_date", [request.date])
    
    detail_str = f"<li>Room: {request.room_name} | Date: {request.date}</li>"
    if action.lower() == "approved":
        request.admin_approved = action.capitalize()
        for d_item in date_list:
            if isinstance(d_item, str):
                parsed_date = datetime.strptime(d_item, "%Y-%m-%d").date()
            else:
                parsed_date = d_item
            db.add(ReservedData(
                reserved_id=request.request_id,
                owner=request.request_by,
                date=parsed_date,
                room_name=request.room_name,
                start_time=request.start_time,
                end_time=request.end_time,
                propose=request.propose,
                title=request.title,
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
            await create_event(request.request_id, db)
            await send_email_approved(EmailModel(addresses=[request.request_by]), detail_str)
            return {"status": "success", "message": f"{action} {request_id} request(s)"}
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    elif action.lower() == "cancel":
        if request.admin_approved.lower() == "approved":
            await delete_calendar_events(request_id[0], db)
            db.execute(delete(ReservedData).where(ReservedData.reserved_id.in_(request_id)))
        db.execute(update(ReservationRequest).where(ReservationRequest.request_id.in_(request_id)).values({
            "rejected_reason": "",
            "admin_approved": "Pending"
        }))
        db.commit()
        await send_email_unapproved(EmailModel(addresses=[request.request_by]), detail_str)
        return {"status": "success", "message": "Canceled and removed from calendar"}

    else:
        rejected = db.execute(update(ReservationRequest).where(ReservationRequest.request_id.in_(request_id)).values({
            "rejected_reason": f"{comment.reason}",
            "admin_approved": action.capitalize()
        }).execution_options(synchronize_session=False))

        try:
            db.commit()
            await send_email_reject(EmailModel(addresses=[request.request_by]), comment.reason, detail_str)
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
    check_for_pending_stmt = select(ReservationRequest).where(and_(
        ReservationRequest.room_name == room_name,or_(
        func.lower(ReservationRequest.admin_approved) != "rejected",
        func.lower(ReservationRequest.professor_approved) != "rejected"  
        )
    ))
    pending_request = db.execute(check_for_pending_stmt).scalars().first()

    if pending_request:
        raise HTTPException(
            status_code=400,
            detail="Cannot edit room because it has pending reservation requests."
        )

    new_room_name = formData.room_name.upper()
    # Duping Checking
    if new_room_name != room_name:
        check_stmt = select(RoomData).where(RoomData.room_name == new_room_name)
        existing_room = db.execute(check_stmt).scalars().first()
        
        if existing_room:
            # ส่ง Error 400 กลับไปบอก Frontend ว่าชื่อนี้มีคนใช้แล้ว
            raise HTTPException(
                status_code=400, 
                detail=f"Room '{new_room_name}' already exist!"
            )
        
    statement = select(RoomData).where(RoomData.room_name == room_name)
    room = db.execute(statement).scalars().first()

    if not room:
        return {"status": "failed", "message": "No Room Found"}

    # room.room_name = formData.room_name.upper()
    # room.capacity = formData.capacity
    # room.type = formData.type.capitalize()
    # room.description = formData.description

    try:
        update_stmt = (
            update(RoomData)
            .where(RoomData.room_name == room_name)
            .values(
                room_name=new_room_name,
                capacity=formData.capacity,
                type=formData.type.capitalize(),
                description=formData.description
            )
        )
        
        db.execute(update_stmt)
        db.commit()
        return {"status": "success", "message": "Room updated"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.delete('/{room_name}')
async def delete_room(
    room_name: str,
    db: Session = Depends(get_db)
):
    
    check_stmt = select(ReservationRequest).where(ReservationRequest.room_name == room_name)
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

    if room.google_calendar_id:
        try:
            service = get_calendar_service()
            service.calendars().delete(calendarId=room.google_calendar_id).execute()
        except Exception as e:
            print(f"Warning: Failed to delete Google Calendar (ID: {room.google_calendar_id}). Error: {e}")
    images_name = db.execute(select(RoomImage.image_name).where(RoomImage.room_name == room_name)).scalars().all()
    
    for image in images_name:
        file_path = f"{room_name}/{image.lower()}"
        supabase.storage.from_("rooms-images").remove([file_path])
        
    try:
        db.delete(room)
        db.commit()
        return {"status": "success", "message": f"Room {room_name} and its associated data deleted"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.get('/request_list', response_model=list[RequestList])
def get_admin_request_list(
    filter_by: Optional[str] = None,
    db: Session = Depends(get_db)
):
    
    query = select(ReservationRequest).where(
        ReservationRequest.professor_approved == "Approved")
    if filter_by:
        query = query.where(ReservationRequest.admin_approved == filter_by)
    statement = query.order_by(ReservationRequest.request_at.desc())
    result = db.execute(statement)
    requests = result.scalars().all()
    return requests

@router.post("/add_images/{room_name}")
async def upload_room_images(
    room_name: str, 
    upload_images: List[UploadFile] = File(...), 
    db: Session = Depends(get_db)
):
    uploaded_files_info = []
    
    for image in upload_images:
        contents = await image.read()
        
        file_path = f"{room_name}/{image.filename.lower()}"
        
        try:
            supabase.storage.from_("rooms-images").upload(
                path=file_path,
                file=contents,
                file_options={"content-type": image.content_type, "upsert": "true"}
            )
            public_url = supabase.storage.from_("rooms-images").get_public_url(file_path)
            new_image_record = RoomImage(
                room_name=room_name,
                image_name=image.filename,
                content_type=image.content_type,
                image_url=public_url,
            )
            db.add(new_image_record)
            print(public_url)
        except Exception as e:
            db.rollback()
            print(str(e))
            raise HTTPException(status_code=500, detail=f"Failed to upload {image.filename}: {str(e)}")
        
        uploaded_files_info.append({"filename": image.filename, "size": len(contents)})
        
    db.commit()
    return {"message": "Photos saved directly to database", "files": uploaded_files_info}
