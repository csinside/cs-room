from typing import List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status, Request
from fastapi_csrf_protect import CsrfProtect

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
from sqlalchemy.exc import OperationalError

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
    except Exception as e:
        return str(e)


@router.post('/add_room')
async def add_room(
    request: Request,
    formData: RoomDataForm,
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db)
):
    await csrf_protect.validate_csrf(request)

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
    request: Request,
    request_id: list[int],
    action: str, comment: AdminCommentForm,
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db)
):
    await csrf_protect.validate_csrf(request)
    try:
        room_subquery = select(ReservationRequest.room_name).where(ReservationRequest.request_id.in_(request_id))
        db.execute(select(RoomData).where(RoomData.room_name.in_(room_subquery)).with_for_update(nowait=True)).all()
        
        statement = select(ReservationRequest).where(ReservationRequest.request_id.in_(request_id)).with_for_update(nowait=True)
        requests = db.execute(statement).scalars().all()

        
        if not requests:
            return {"status": "failed", "message": f"No request ID: {request_id}"}
        success = 0
        for req in requests:
            date_list = req.multiple_request_details.get("all_date", [req.date])
            detail_str = f"<li>Room: {req.room_name} | Date: {req.date}</li>"
            if action.lower() in ["approved", "rejected"] and req.admin_approved.lower() != "pending":
                continue
            if action.lower() == "cancel" and req.admin_approved.lower() == "pending":
                continue
            if action.lower() == "approved":
                req.admin_approved = action.capitalize()
                for d_item in date_list:
                    if isinstance(d_item, str):
                        parsed_date = datetime.strptime(d_item, "%Y-%m-%d").date()
                    else:
                        parsed_date = d_item
                    db.add(ReservedData(
                        reserved_id=req.request_id,
                        owner=req.request_by,
                        date=parsed_date,
                        room_name=req.room_name,
                        start_time=req.start_time,
                        end_time=req.end_time,
                        propose=req.propose,
                        title=req.title,
                    ))
                    db.flush()
                    clean_up_invalid_request(
                        date=req.date,
                        st=req.start_time,
                        ed=req.end_time,
                        room=req.room_name,
                        id=req.request_id,
                        db=db
                    )
                await create_event(req.request_id, db)
                await send_email_approved(EmailModel(addresses=[req.request_by]), detail_str)
            elif action.lower() == "cancel":
                if req.admin_approved.lower() == "approved":
                    await delete_calendar_events(req.request_id, db)
                    db.execute(delete(ReservedData).where(ReservedData.reserved_id == req.request_id))
                    db.flush()
                db.execute(update(ReservationRequest).where(ReservationRequest.request_id == req.request_id).values({
                    "rejected_reason": "",
                    "admin_approved": "Pending"
                }))
                await send_email_unapproved(EmailModel(addresses=[req.request_by]), detail_str)

            else:
                db.execute(update(ReservationRequest).where(ReservationRequest.request_id == req.request_id).values({
                    "rejected_reason": f"{comment.reason}",
                    "admin_approved": action.capitalize()
                }).execution_options(synchronize_session=False))
                await send_email_reject(EmailModel(addresses=[req.request_by]), comment.reason, detail_str)
            success += 1
        db.commit()
        return {"status": "success", "message": f"Success {action} {success} request(s)!!"}
    except OperationalError as e:
        db.rollback()
        raise HTTPException(status_code=409,detail= "A reservation conflict has occurred. This record is currently being modified by another administrator.")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.post('/edit/{room_name}')
async def edit_room(
    request: Request,
    room_name: str,
    formData: RoomDataForm,
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db)
):
    await csrf_protect.validate_csrf(request)
    soft_delete = delete(ReservationRequest).where(
    ReservationRequest.room_name == room_name,
    or_(func.lower(ReservationRequest.admin_approved) == "rejected",
        func.lower(ReservationRequest.professor_approved) == "rejected"))
    
    db.execute(soft_delete)
    db.flush
    
    check_for_pending_stmt = select(ReservationRequest).where(ReservationRequest.room_name == room_name)
    pending_request = db.execute(check_for_pending_stmt).scalars().first()

    if pending_request:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Cannot edit room because it has reservation requests."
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
    request: Request,
    room_name: str,
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db)
):
    await csrf_protect.validate_csrf(request)
    soft_delete = delete(ReservationRequest).where(
        ReservationRequest.room_name == room_name,
        or_(func.lower(ReservationRequest.admin_approved) == "rejected",
            func.lower(ReservationRequest.professor_approved) == "rejected"))
    
    db.execute(soft_delete)
    db.flush
    
    check_stmt = select(ReservationRequest).where(ReservationRequest.room_name == room_name)
    existing_request = db.execute(check_stmt).scalars().first()

    if existing_request:
        db.rollback()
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
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    
    query = select(ReservationRequest).where(ReservationRequest.professor_approved == "Approved")
    if filter_by:
        query = query.where((ReservationRequest.admin_approved == filter_by))
    statement = query.order_by(ReservationRequest.request_at.desc())
    result = db.execute(statement)
    requests = result.scalars().all()
    return requests

@router.post("/add_images/{room_name}")
async def upload_room_images(
    request: Request,
    room_name: str, 
    upload_images: List[UploadFile] = File(...), 
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db)
):
    uploaded_files_info = []
    await csrf_protect.validate_csrf(request)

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
