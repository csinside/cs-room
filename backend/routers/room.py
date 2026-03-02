import base64
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from app.db.models import RoomData, ReservedData, RoomImage
from app.db.database import get_db
from sqlalchemy import func, select

router = APIRouter(tags=["Room"], prefix="/room")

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
    image = db.execute(select(RoomImage).where(RoomImage.room_name == room_name)).scalars().first()
    if not image:
        raise HTTPException(status_code=404, detail="No images for this room")
    return Response(content=image.image_data, media_type=image.content_type)

@router.get("/get_single_image/")
def get_room_image(room_name: str, id : str,  db: Session = Depends(get_db)):
    room_name = room_name.upper()
    image = db.execute(select(RoomImage).where(RoomImage.room_name == room_name, RoomImage.id == id)).scalars().first()
    if not image:
        raise HTTPException(status_code=404, detail="No images for this room")
    return Response(content=image.image_data, media_type=image.content_type)

@router.get("/get_all_images/{room_name}")
def get_room_images(room_name: str, db: Session = Depends(get_db)):
    room_name = room_name.upper()
    image = db.execute(select(RoomImage).where(RoomImage.room_name == room_name)).scalars().all()
    if not image:
        raise HTTPException(status_code=404, detail="No images for this room")
    image_responses = []
    #for img in image:
    #    encoded_string = base64.b64encode(img.image_data).decode('utf-8')
    #    image_responses.append({
    #        "content_type": img.content_type,
    #        "image_data": encoded_string
    #    })
    #return {"image": image_responses}
    for img in image:
        image_responses += [f"{img.id}"]
    return {"images" : image_responses}
