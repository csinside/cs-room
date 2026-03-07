import base64
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, Request
from fastapi_csrf_protect import CsrfProtect

from sqlalchemy.orm import Session
from sqlalchemy import func, select
from supabase import Client, create_client

from app.db.models import RoomData, ReservedData, RoomImage
from app.db.database import get_db
from app.config import settings

import supabase

router = APIRouter(tags=["Room"], prefix="/room")
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

@router.get("")
def get_all_room_data(
    db: Session = Depends(get_db),
    room_name: Optional[str] = None,
    room_type: Optional[list[str]] = Query(None),
    capacity: Optional[int] = None,
):
    statement = select(RoomData).order_by(RoomData.room_name)
    if isinstance(room_type, str):
        room_type = [room_type]
    if room_type:
        room_type = [r.lower() for r in room_type] 
    
    if room_name:
        statement = statement.where(func.lower(RoomData.room_name).ilike(f"%{room_name.lower()}%"))
    
    if room_type:
        statement = statement.where(func.lower(RoomData.type).in_(room_type))
        
    if capacity:
        statement = statement.where(RoomData.capacity >= capacity)
    
    all_room = db.execute(statement).scalars().all()
    
    return all_room


@router.get('/{room_name}/reservation')
def get_reservation_data(
    room_name: str,
    db: Session = Depends(get_db)
):
    statement = (
        select(ReservedData)
        .where(
            ReservedData.room_name == room_name,
        )
        .order_by(ReservedData.end_time)
    )
    data = db.execute(statement).scalars().all()

    if not data:
        return {"events": []}

    formatted_events = []
    for row in data:
        start_datetime = f"{row.date}T{row.start_time}"
        end_datetime = f"{row.date}T{row.end_time}"
        formatted_events.append({
            "title": row.title,
            "start": start_datetime,
            "end": end_datetime,
            "extendedProps": {
                "propose": row.propose,
                "owner": row.owner,
                "room_name": row.room_name
            }
        })
    return {"events": formatted_events}

@router.get("/get_thumbnail_image/{room_name}")
def get_room_image(room_name: str, db: Session = Depends(get_db)):
    room_name = room_name.upper()
    image_url = db.execute(select(RoomImage.image_url).where(RoomImage.room_name == room_name)).scalars().first()
    if not image_url:
        raise HTTPException(status_code=404, detail="No images for this room")
    return image_url

@router.get("/get_all_images/{room_name}")
def get_room_images(room_name: str, name_only: bool = False, db: Session = Depends(get_db)):
    room_name = room_name.upper()
    if name_only:
        image_name = db.execute(select(RoomImage.image_name).where(RoomImage.room_name == room_name)).scalars().all()
        if not image_name:
            raise HTTPException(status_code=404, detail="No images for this room")
        return image_name
    
    images_url = db.execute(select(RoomImage.image_url).where(RoomImage.room_name == room_name)).scalars().all()
    if not images_url:
        raise HTTPException(status_code=404, detail="No images for this room")
    return images_url

@router.delete("/delete_image")
async def delete_image(
    request: Request,
    room_name: str, 
    image_name: str, 
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db)
):
    await csrf_protect.validate_csrf(request)
    try:
        image_to_delete = db.execute(select(RoomImage).where(RoomImage.image_name == image_name)).scalars().first()
        file_path = f"{room_name}/{image_name.lower()}" 
        supabase.storage.from_("rooms-images").remove([file_path])
        db.delete(image_to_delete)
        db.commit()
    except HTTPException as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Somethings Went Wrong")
    
