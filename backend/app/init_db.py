from .database import Base, engine
from .models import User, ReservationRequest, Rooms, RoomImages

def create_table():
    Base.metadata.create_all(bind=engine)
