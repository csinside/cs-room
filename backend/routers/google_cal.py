import base64
import json
from datetime import date, time, datetime
from google.oauth2 import service_account
from googleapiclient.discovery import HttpError, build
from fastapi import Depends, HTTPException, APIRouter
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.config import settings
from app.db.models import GoogleEventData, ReservedData, RoomData, User
from app.db.database import get_db
from app.authentication.users_handler import get_current_user
import asyncio

router = APIRouter(tags=["Google Calendar"])
class EventFormData(BaseModel):
    owner: str
    title: str
    propose: str  
    room_name: str
    date: date
    start_time: time
    end_time: time

def get_calendar_service():
    """Authenticates and returns the Google Calendar API service."""
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    try:
        cred_base64 = settings.GOOGLE_CREDENTIAL
        cred_base64 = ''.join(cred_base64.split("\\"))
        decode = (base64.b64decode(cred_base64)).decode('utf-8')
        cred_json = json.loads(decode)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Google credentials error: {str(e)}"
        )
    creds = service_account.Credentials.from_service_account_info(cred_json, scopes=SCOPES)
    return build('calendar', 'v3', credentials=creds)

def create_google_cal_id(name: str):
    try:
        service = get_calendar_service()
        calendar_body = {
            'summary': f"{name}",
            'timeZone': 'Asia/Bangkok'
        }
        public_rule = {
            'role': 'reader',
            'scope': {'type': 'default'}
        }
        created_calendar = service.calendars().insert(body=calendar_body).execute()
        google_cal_id = created_calendar['id']
        service.acl().insert(calendarId=google_cal_id, body=public_rule).execute()
        return google_cal_id
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create Google Calendar: {str(e)}")

async def create_event(res_id: int, db: Session):
    all_data = db.execute(select(ReservedData).where(ReservedData.reserved_id == res_id)).scalars().all()
    service = get_calendar_service()
    if not all_data:
        print(f"Error: Reservation {res_id} not found")
        return None, None
    for res in all_data:
        print(res.date)
        try:
            start_dt = datetime.combine(res.date, res.start_time).isoformat()
            end_dt = datetime.combine(res.date, res.end_time).isoformat()
            
            event_body = {
                'summary': res.title,
                'location': res.room_name,
                'description': f"Purpose: {res.propose}",
                'start': {'dateTime': start_dt, 'timeZone': 'Asia/Bangkok'},
                'end': {'dateTime': end_dt, 'timeZone': 'Asia/Bangkok'},
            }
            
            def insert_google_event_sync():
                return service.events().insert(
                    calendarId=settings.MASTER_CALENDAR_ID, 
                    body=event_body
                ).execute()
                
            created_event = await asyncio.to_thread(insert_google_event_sync)
            
            g_event_id = created_event.get('id')
            sync_log = GoogleEventData(
                reserved_id=res.reserved_id,
                room_name=res.room_name,
                google_event_id=g_event_id,
                is_user_sync=False,
                is_room_sync=False,      
            )
            db.add(sync_log)
            db.commit() 
        except Exception as e:
            db.rollback()
            print(f"Google Calendar Event Creation Error: {e}")
            return None, None

@router.post('/room_calendar/sync_data/{room_name}')
async def sync_room_events_to_google(room_name: str, db: Session = Depends(get_db)):
    service = get_calendar_service()

    target_room = db.execute(
        select(RoomData).where(RoomData.room_name == room_name)
    ).scalar_one_or_none()
    
    if not target_room or not target_room.google_calendar_id:
        return {"message": f"No Google Calendar linked to room {room_name}"}

    pending_syncs = db.execute(
        select(GoogleEventData.reserved_id)
        .where(
            GoogleEventData.room_name == room_name,
            GoogleEventData.is_room_sync == False
        )
        .distinct()
    ).scalars().all()

    if not pending_syncs:
        return {"message": "No reservations found to sync for this room."}

    success_count = 0
    error_count = 0
    for res_id in pending_syncs:
        res_dates = db.execute(
            select(ReservedData)
            .where(ReservedData.reserved_id == res_id)
            .order_by(ReservedData.date, ReservedData.start_time)
        ).scalars().all()
        sync_logs = db.execute(
            select(GoogleEventData)
            .where(
                GoogleEventData.reserved_id == res_id,
                GoogleEventData.room_name == room_name,
                GoogleEventData.is_room_sync == False
            )
            .order_by(GoogleEventData.id)
        ).scalars().all()

        for res, sync_row in zip(res_dates, sync_logs):
            try:
                start_dt = datetime.combine(res.date, res.start_time).isoformat()
                end_dt = datetime.combine(res.date, res.end_time).isoformat()
                
                event_body = {
                    'id': sync_row.google_event_id, 
                    'summary': res.title,
                    'location': res.room_name,
                    'description': f"Purpose: {res.propose}",
                    'start': {'dateTime': start_dt, 'timeZone': 'Asia/Bangkok'},
                    'end': {'dateTime': end_dt, 'timeZone': 'Asia/Bangkok'},
                }

                def insert_function():
                    service.events().insert(
                        calendarId=target_room.google_calendar_id, 
                        body=event_body
                    ).execute()
                    sync_row.is_room_sync = True
                    success_count += 1
                
                await asyncio.to_thread(insert_function)
                
            except Exception as e:
                print(f"Failed to sync reservation {res_id} on {res.date}: {e}")
                error_count += 1
        db.commit(),

    return {
        "status": "completed",
        "message": f"Successfully synced {success_count} events to {room_name}. Failed: {error_count}."
    }
    
@router.post('/user_calendar/sync_data')
async def sync_user_events_to_google(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = get_calendar_service()
    
    if not current_user or not current_user.google_calendar_id:
        return {"message": f"No Google Calendar linked to user {current_user.cmu_email}"}

    pending_syncs = db.execute(
        select(GoogleEventData.reserved_id)
        .join(ReservedData, GoogleEventData.reserved_id == ReservedData.reserved_id)
        .where(
            ReservedData.owner == current_user.cmu_email,
            GoogleEventData.is_user_sync == False
        )
        .distinct()
    ).scalars().all()

    if not pending_syncs:
        return {"message": "No events to sync."}

    success_count = 0
    error_count = 0
    for res_id in pending_syncs:
        res_dates = db.execute(
            select(ReservedData)
            .where(ReservedData.reserved_id == res_id)
            .order_by(ReservedData.date, ReservedData.start_time)
        ).scalars().all()

        sync_logs = db.execute(
            select(GoogleEventData)
            .where(
                GoogleEventData.reserved_id == res_id,
                GoogleEventData.is_user_sync == False
            )
            .order_by(GoogleEventData.id)
        ).scalars().all()

        for res, sync_row in zip(res_dates, sync_logs):
            try:
                start_dt = datetime.combine(res.date, res.start_time).isoformat()
                end_dt = datetime.combine(res.date, res.end_time).isoformat()
                
                event_body = {
                    'id': sync_row.google_event_id, 
                    'summary': res.title,
                    'location': res.room_name,
                    'description': f"Purpose: {res.propose}",
                    'start': {'dateTime': start_dt, 'timeZone': 'Asia/Bangkok'},
                    'end': {'dateTime': end_dt, 'timeZone': 'Asia/Bangkok'},
                }

                def insert_function():
                    service.events().insert(
                        calendarId=current_user.google_calendar_id, 
                        body=event_body
                    ).execute()
                    
                    sync_row.is_user_sync = True
                    success_count += 1
                await asyncio.to_thread(insert_function)
            except Exception as e:
                print(f"Failed to sync user reservation {res_id} on {res.date}: {e}")
                error_count += 1
        db.commit()

    return {
        "status": "completed",
        "message": f"Successfully synced {success_count} events to {current_user.cmu_email}. Failed: {error_count}."
    }
    

async def delete_calendar_events(reserved_id: int, db: Session):    
    sync_records = db.execute(
        select(GoogleEventData).where(GoogleEventData.reserved_id == reserved_id)
    ).scalars().all()
        
    if not sync_records:
        return {"message": f"No calendar events found for reservation {reserved_id}."}

    deleted_count = 0
    error_count = 0

    for record in sync_records:
        room_calendar_id = None
        user_calendar_id = None
        
        if record.room_name:
            room_data = db.execute(
                select(RoomData).where(RoomData.room_name == record.room_name)
            ).scalar_one_or_none()
            if room_data:
                room_calendar_id = room_data.google_calendar_id
                
        if record.reserved_id:
            user_data = db.execute(
                select(ReservedData).where(ReservedData.reserved_id == record.reserved_id)
            ).scalars().first()
            
            if user_data:
                user_record = db.execute(
                    select(User).where(User.cmu_email == user_data.owner)
                ).scalars().first()
                
                if user_record: 
                    user_calendar_id = user_record.google_calendar_id

        def safe_delete(target_calendar_id, target_name):
            nonlocal deleted_count, error_count
            if not target_calendar_id:
                return 
            
            service = get_calendar_service()
                
            try:
                service.events().delete(
                    calendarId=target_calendar_id,
                    eventId=record.google_event_id
                ).execute()
                deleted_count += 1
                
            except HttpError as e:
                if e.resp.status == 404:
                    print(f"Event already missing from {target_name} calendar. Proceeding.")
                    deleted_count += 1 
                else:
                    print(f"Google API Error deleting from {target_name} calendar: {e}")
                    error_count += 1
            except Exception as e:
                print(f"Unexpected error on {target_name} calendar: {e}")
                error_count += 1
            print(f"Successfully delete event for {target_name}")
                
        master_deletion = asyncio.to_thread(safe_delete, settings.MASTER_CALENDAR_ID, "Master")
        room_deletion =  asyncio.to_thread(safe_delete, room_calendar_id, f"Room {record.room_name}")
        user_deletion = asyncio.to_thread(safe_delete, user_calendar_id, "User")
        
        await asyncio.gather(*[master_deletion, room_deletion, user_deletion])
        db.delete(record)
    try:
        db.commit()
    except HTTPException as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "status": "completed",
        "message": f"Successfully cleared {deleted_count} calendar instances. DB cleaned. Errors: {error_count}."
    }
    
@router.get('/master_calendar/id')
def get_master_calendar_id():
    return settings.MASTER_CALENDAR_ID;

@router.delete('/admin/calendars/{calendar_id}/empty')
async def empty_calendar_events(calendar_id: str, user: User = Depends(get_current_user)):
    """
    Deletes every event in a specific calendar.
    Uses .clear() for the primary bot calendar, and a deletion loop for secondary calendars.
    """
    if user.role.lower() != "admin":
        return {"message" : "Access denied. Admin only"}
    service = get_calendar_service()
    
    # 1. Check if it is the Primary Calendar
    try:
        calendar = service.calendars().get(calendarId=calendar_id).execute()
        
        if calendar.get('primary'):
            # Fast path: Clear the primary calendar instantly
            service.calendars().clear(calendarId=calendar_id).execute()
            return {"status": "success", "message": "Primary calendar cleared successfully."}
            
    except HttpError as e:
        raise HTTPException(status_code=400, detail=f"Error accessing calendar: {str(e)}")

    # 2. Slow path: Secondary calendar (Master Calendar, Room Calendars, etc.)
    page_token = None
    deleted_count = 0
    error_count = 0

    try:
        while True:
            # Fetch a batch of active events
            events_result = service.events().list(
                calendarId=calendar_id,
                pageToken=page_token,
                maxResults=2500,
                showDeleted=False
            ).execute()
            
            events = events_result.get('items', [])
            
            # Loop through and snipe them one by one
            for event in events:
                try:
                    service.events().delete(
                        calendarId=calendar_id,
                        eventId=event['id']
                    ).execute()
                    deleted_count += 1
                except HttpError as e:
                    print(f"Failed to delete event {event['id']}: {e}")
                    error_count += 1
            
            # Check for the next page of events
            page_token = events_result.get('nextPageToken')
            if not page_token:
                break 

        return {
            "status": "completed",
            "message": f"Successfully wiped {deleted_count} events from {calendar.get('summary', 'the calendar')}. Errors: {error_count}."
        }

    except HttpError as e:
         raise HTTPException(status_code=500, detail=f"Failed to fetch/delete events: {str(e)}")