from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import settings

engine = create_engine(
    settings.SQLALCHEMY_DATABASE_URL,
    pool_size=10,          # Keep 10 connections open and ready
    max_overflow=20,       # Allow up to 20 extra connections during heavy traffic
    pool_timeout=30,       # Give up if waiting more than 30 seconds for a connection
    pool_recycle=1800,     # Refresh connections every 30 mins to prevent database disconnects
    pool_pre_ping=True     # Test connections before using them to prevent "server has gone away" errors
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
