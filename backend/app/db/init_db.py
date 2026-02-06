from .database import Base, engine
from .models import User, UserRequest, ReservedData, RoomData

def create_table():
    Base.metadata.create_all(bind=engine)
