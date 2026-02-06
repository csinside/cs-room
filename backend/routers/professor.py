from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from app.db.models import UserRequest
from app.db.database import get_db 
from sqlalchemy.orm.attributes import flag_modified
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from datetime import date, time

router = APIRouter(tags=["Professor"], prefix="/professor")

class RequestList(BaseModel):
    request_id: int
    request_by: str
    title: str
    activities: list[str] | None
    propose: str
    date: date
    start_time: time
    end_time: time
    status: str

    model_config = ConfigDict(from_attributes=True)
    
class ProfessorComment(BaseModel):
    reason: Optional[str] = None

@router.get('/request_list')
def get_request_list(db : Session = Depends(get_db), response_model=list[RequestList]):
    requests = db.query(UserRequest).all()
    if not requests:
        return {"message": "No Request"}
    return requests

@router.post('/request_list/{request_id}/{action}')
def request_permit(request_id: int, action: str, comment: ProfessorComment ,db: Session = Depends(get_db)):
    request = db.query(UserRequest).filter(
        UserRequest.request_id == request_id,
        UserRequest.professor_approved == "Pending").first()
    if not request:
        raise HTTPException(status_code=404, detail="Request Not Found")
    request.professor_approved = action
    if comment.reason:
        request.reason = comment.reason
    flag_modified(request, 'professor_approved')
    db.commit()
    
    return {"status": "success", "message": f"Request {request_id} has been {request.professor_approved}"}
    
