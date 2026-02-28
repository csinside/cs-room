import os
from datetime import date, time, datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from fastapi import Depends, HTTPException, APIRouter
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.config import settings
from app.db.models import ReservedData, RoomData
from app.db.database import get_db
from time import sleep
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
    current_dir = os.path.dirname(os.path.abspath(__file__))
    cred_path = os.path.join(current_dir, 'google_calendar_service.json')

    if not os.path.exists(cred_path):
        raise HTTPException(
            status_code=500,
            detail=f"Google credentials not found. Expected at: {cred_path}"
        )

    creds = service_account.Credentials.from_service_account_file(
        cred_path, scopes=SCOPES)
    return build('calendar', 'v3', credentials=creds)

def create_google_cal_id(room_name: str):
    """Creates a new calendar for a room and makes it public."""
    try:
        service = get_calendar_service()
        calendar_body = {
            'summary': f"Room: {room_name}",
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

def create_event(formData: EventFormData, db: Session):
    """Creates an event on Google Calendar with dynamic coloring."""
    room_data = db.execute(
        select(RoomData).where(RoomData.room_name == formData.room_name)
    ).scalars().first()
    
    calendar_id = room_data.google_calendar_id if room_data else None
    
    if not calendar_id:
        print(f"Warning: No Google Calendar linked to room {formData.room_name}")
        return None, None
    try:
        service = get_calendar_service()
        start_dt = datetime.combine(formData.date, formData.start_time).isoformat()
        end_dt = datetime.combine(formData.date, formData.end_time).isoformat()
        
        event_body = {
            'summary': formData.title,
            'description': f"Requested by: {formData.owner}\nPurpose: {formData.propose}",
            'colorId': 5,  # This changes the block color
            'start': {'dateTime': start_dt, 'timeZone': 'Asia/Bangkok'},
            'end': {'dateTime': end_dt, 'timeZone': 'Asia/Bangkok'},
        }
        
        created_event = service.events().insert(
            calendarId=calendar_id, 
            body=event_body
        ).execute()
        
        return created_event.get('id'), created_event.get('htmlLink')

    except Exception as e:
        print(f"Google Calendar Event Creation Error: {e}")
        return None, None
    
@router.get('/master_calendar/id')
def get_master_calendar_id():
    return settings.MASTER_CALENDAR_ID;

@router.post('/master_calendar/sync-all')
def sync_all_events_to_google(db: Session = Depends(get_db)):
    service = get_calendar_service()
    all_reservations = db.execute(select(ReservedData)).scalars().all()
    
    if not all_reservations:
        return {"message": "No reservations found to sync."}
        
    success_count = 0
    error_count = 0

    for res in all_reservations:
        event_body = {
            'summary': res.title,
            'location': res.room_name,
            'description': f"Owner: {res.owner}\nPurpose: {res.propose}",
            'start': {
                'dateTime': f"{res.date}T{res.start_time}",
                'timeZone': 'Asia/Bangkok',
            },
            'end': {
                'dateTime': f"{res.date}T{res.end_time}",
                'timeZone': 'Asia/Bangkok',
            },
        }
        master_event_body = event_body.copy()
        master_event_body['summary'] = f"[{res.room_name}] {res.title}"
        
        try:
            service.events().insert(
                calendarId=settings.MASTER_CALENDAR_ID, 
                body=master_event_body
            ).execute()
            
            success_count += 1
            
        except Exception as e:
            print(f"Failed to sync reservation {res.id}: {e}")
            error_count += 1
        sleep(0.15)

    return {
        "status": "completed",
        "message": f"Successfully synced {success_count} events. Failed: {error_count}."
    }