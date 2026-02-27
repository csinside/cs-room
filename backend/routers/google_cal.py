import os
from datetime import date, time, datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from fastapi import HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db.database import get_db
from app.db.models import RoomData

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