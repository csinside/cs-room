from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi_csrf_protect import CsrfProtect
from app.db.models import ReservationRequest, User
from app.db.database import get_db
from app.config import getAdminList
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from datetime import date, time, datetime
from app.authentication.users_handler import get_current_user
from app.mail import mailService, create_msg, send_email_reject, send_email_new_reservation, EmailModel

def professor_only(user: User = Depends(get_current_user)):
    role = user.role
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
    is_multiple_request : bool
    multiple_request_details: dict = {}
    title: str
    room_name: str
    propose: str
    date: date
    start_time: time
    end_time: time
    professor_approved: str
    admin_approved: str
    rejected_reason: str

    model_config = ConfigDict(from_attributes=True)

class ProfessorComment(BaseModel):
    reason: Optional[str] = None

@router.post('/approved')
async def request_permit(
    request: Request,
    request_id: list[int],
    action: str, comment: ProfessorComment,
    csrf_protect: CsrfProtect = Depends(),
    db: Session = Depends(get_db)
):

    await csrf_protect.validate_csrf(request)
    
    statement = select(ReservationRequest).where(
        ReservationRequest.request_id.in_(request_id),
        func.lower(ReservationRequest.professor_approved) == "pending"
    )
    requests = db.execute(statement).scalars().all()
    
    if not requests:
        return {"status": "failed", "message": "No pending requests found for these IDs"}

    success_ids = []
    email = ""
    details_str = ""
    for req in requests:
        req.professor_approved = action.capitalize()
        email = req.request_by
        if comment.reason and action.lower() == "rejected":
            req.rejected_reason = comment.reason
            detail_str = f"<li>Room: {req.room_name} | Date: {req.date}</li>"
        else:
            detail_str = f"<li>Room: {req.room_name} | Date: {req.date}</li><li>By: {req.request_by}</li><li>Title: {req.title}</li><li>Purpose: {req.propose}</li>"
        success_ids.append(req.request_id)

    try:
        db.commit()

        # 3. Handle Email Notification if Rejected
        email_payload = EmailModel(addresses=[email])
        if action.lower() == "rejected":
            await send_email_reject(email_payload, comment.reason, detail_str)

        else:
            await send_email_new_reservation(EmailModel(addresses=getAdminList()), detail_str)

        return {"status": "success", "message": f"Requests {success_ids} set to {action}"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get('/request_list', response_model=list[RequestList])
def get_request_list(db: Session = Depends(get_db), user: User=Depends(get_current_user)):
    statement = select(ReservationRequest).where(
        ReservationRequest.to_professor == user.cmu_email
        ).order_by(ReservationRequest.request_at.desc())
    requests = db.execute(statement).scalars().all()
    if not requests:
        return []         
    return requests
