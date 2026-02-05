import string
import secrets
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from fastapi_sso.sso.google import GoogleSSO

from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User
from app.authentication.users_handler import (
    get_password_hash, 
    verify_password, 
    create_access_token, 
    settings
)

from app.config import settings
from pydantic import BaseModel

router = APIRouter(tags=['Authentication'])
# logging.info(f"{settings.BASE_BACKEND_URL}/google/callback")

# --- 1. Initialize Google SSO ---
# Ensure these are in your settings/env variables
google_sso = GoogleSSO(
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    # This must match exactly what you put in Google Cloud Console
    redirect_uri=f"{settings.BASE_BACKEND_URL}/google/callback", 
    allow_insecure_http=True  # Set to False in production
)

class CreateUser(BaseModel):
    username: str
    password: str

@router.post("/register")
def register(user: CreateUser, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user.username).first():
        raise HTTPException(status_code=400, detail="User already exists")
    hashed = get_password_hash(user.password)
    new_user = User(username=user.username, hashed_password=hashed)
    db.add(new_user)
    db.commit()
    return {"message": "User created successfully"}

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/google/login")
async def google_login():
    return await google_sso.get_login_redirect()

@router.get("/google/callback")
async def google_callback(request: Request, db: Session = Depends(get_db)):

    # Verify the login and get user info
    try:
        google_user = await google_sso.verify_and_process(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Check if this user already exists in your DB (using email as username)
    user = db.query(User).filter(User.username == google_user.email).first()

    if not user:
        # Auto-register the user if they don't exist
        # set a dummy password since they use SSO
        random_password = get_password_hash(''.join(secrets.choice(string.ascii_uppercase + string.digits) for i in range(8)))
        new_user = User(
            username=google_user.display_name, 
            hashed_password=random_password
            # Add other fields like full_name or picture if your model has them
            # full_name=google_user.display_name 
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        user = new_user

    # Create your JWT token for the user
    access_token = create_access_token(data={"sub": user.username})

    return RedirectResponse(url=f"{settings.BASE_FRONTEND_URL}?token={access_token}")
