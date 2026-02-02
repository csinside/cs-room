from .database import Base, engine
from .models import User, ReservationRequest, ReservedData, RoomsData

def create_table():
    Base.metadata.create_all(bind=engine)
