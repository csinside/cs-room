from sqlalchemy import delete, func, or_
from datetime import datetime, timedelta
from app.db.models import ReservationRequest
from app.db.database import SessionLocal

def delete_expired_and_rejected_requests():
    db = SessionLocal()
    try:
        current_date = datetime.now().date()
        delay_before_delete = current_date - timedelta(days=1)
        
        rejected_sweep = delete(ReservationRequest).where(
            or_(func.lower(ReservationRequest.admin_approved) == "rejected"
                ,func.lower(ReservationRequest.professor_approved) == "rejected")
        )
        
        expired_reservation = delete(ReservationRequest).where(
            ReservationRequest.date < delay_before_delete
        )

        db.execute(rejected_sweep)
        db.execute(expired_reservation)
        
        db.commit()

    except Exception as e:
        db.rollback()
        