from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from app.db.models import ReservationRequest, User
from app.db.database import get_db
from sqlalchemy.orm.attributes import flag_modified
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from datetime import date, time, datetime
from app.authentication.users_handler import get_current_user


def professor_only(user: User = Depends(get_current_user)):
    role = user["role"]
    if role.lower() != "professor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission. Professor only."
        )
    return user

router = APIRouter(tags=["Professor"], prefix="/professor", dependencies=[Depends(professor_only)])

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

    model_config = ConfigDict(from_attributes=True)

class ProfessorComment(BaseModel):
    reason: Optional[str] = None


from sqlalchemy import select

@router.post('/approved')
def request_permit(request_id: list[int], action: str, comment: ProfessorComment, db: Session = Depends(get_db)):
    statement = select(ReservationRequest).where(
        ReservationRequest.request_id.in_(request_id),
        ReservationRequest.professor_approved == "Pending"
    )
    requests = db.execute(statement).scalars().all()
    
    if not requests:
        return {"status": "failed", "message": "No pending requests found for these IDs"}

    success_ids = []
    for req in requests:
        req.professor_approved = action
        if comment.reason and action == "Rejected":
            req.rejected_reason = comment.reason
        success_ids.append(req.request_id)

    try:
        db.commit()
        return {"status": "success", "message": f"Requests {success_ids} set to {action}"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get('/request_list', response_model=list[RequestList])
def get_request_list(db: Session = Depends(get_db)):
    statement = select(ReservationRequest).order_by(ReservationRequest.request_at.desc())
    requests = db.execute(statement).scalars().all()
    if not requests:
        return []         
    return requests
