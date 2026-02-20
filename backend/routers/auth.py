import string
import secrets
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from fastapi_sso.sso.google import GoogleSSO
from fastapi_sso.sso.github import GithubSSO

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
google_sso = GoogleSSO(
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    # This must match exactly what you put in Google Cloud Console
    redirect_uri=f"{settings.BASE_BACKEND_URL}/google/callback", 

    # Set to False in production in .env
    allow_insecure_http=settings.TESTING 
)

github_sso = GithubSSO(
    client_id=settings.GITHUB_CLIENT_ID,
    client_secret=settings.GITHUB_CLIENT_SECRET,
    redirect_uri=f"{settings.BASE_BACKEND_URL}/github/callback", 
    allow_insecure_http=settings.TESTING 
)

class CreateUser(BaseModel):
    username: str
    password: str
    #role: str #ชั่วคราว

@router.post("/signup")
def register(user: CreateUser, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    hashed = get_password_hash(user.password)

    # TODO solve cmu_email & role null
    new_user = User(
            username=user.username, 
            hashed_password=hashed, 
            #cmu_email="none", 
            role="unverified")
    db.add(new_user)
    db.commit()

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "message": "User created successfully"}

@router.post("/signin")
#def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
def login(form_data: CreateUser, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/google/login")
async def google_login():
    async with google_sso:
        return await google_sso.get_login_redirect()

@router.get("/google/callback")
async def google_callback(request: Request, db: Session = Depends(get_db)):

    # Verify the login and get user info
    try:
        async with google_sso:
            google_user = await google_sso.verify_and_process(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Check if this user already exists in your DB (using email as username)
    user = db.query(User).filter(User.username == google_user.email).first()

    if not user:
        # Auto-register the user if they don't exist
        # set a dummy password since they use SSO
        random_password = get_password_hash(''.join(secrets.choice(string.ascii_uppercase + string.digits) for i in range(16)))
        new_user = User(
            username=google_user.email, 
            hashed_password=random_password,
            #cmu_email="none",
            role="unverified"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        user = new_user

    # Create your JWT token for the user
    access_token = create_access_token(data={"sub": user.username})

    return RedirectResponse(url=f"{settings.BASE_FRONTEND_URL}/signin?token={access_token}")

@router.get("/github/login")
async def github_login():
    async with github_sso:
        return await github_sso.get_login_redirect()

@router.get("/github/callback")
async def github_callback(request: Request, db: Session = Depends(get_db)):
    try:
        async with github_sso:
            github_user = await github_sso.verify_and_process(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


    username_identifier = github_user.email
    user = db.query(User).filter(User.username == username_identifier).first()

    if not user:
        random_password = get_password_hash(''.join(secrets.choice(string.ascii_letters + string.digits) for i in range(16)))

        new_user = User(
            username=github_user.email, 
            hashed_password=random_password,
            #cmu_email="none",
            role="unverified"
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        user = new_user

    access_token = create_access_token(data={"sub": user.username})
    
    # Redirect back to Vue frontend
    return RedirectResponse(url=f"{settings.BASE_FRONTEND_URL}/signin?token={access_token}")
