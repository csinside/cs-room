import string
import secrets
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from fastapi_sso.sso.google import GoogleSSO
from fastapi_sso.sso.github import GithubSSO
from fastapi_csrf_protect import CsrfProtect

from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import JWTError, jwt, ExpiredSignatureError
from smtplib import SMTPRecipientsRefused

from app.config import settings
from app.db.database import get_db
from app.db.models import User
from app.authentication.users_handler import (get_password_hash, verify_password, create_access_token, settings, get_current_user)
from app.mail import mailService,create_msg
from routers.google_cal import create_google_cal_id


router = APIRouter(tags=['Authentication'])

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
    email: str
    password: str

class EmailModel(BaseModel):
    addresses: list[str]

class cmuMailModel(BaseModel):
    cmu_email: str

class otpModel(BaseModel):
    otp: str
    otpToken: str

# --- Plain login/register --- #

@router.post("/signup")
async def register(request: Request, user: CreateUser, csrf_protect: CsrfProtect = Depends(), db: Session = Depends(get_db)):
    await csrf_protect.validate_csrf(request)
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    hashed = get_password_hash(user.password)

    new_user = User(
            email=user.email, 
            hashed_password=hashed, 
            cmu_email=None,
            google_calendar_id=create_google_cal_id(user.email),
            role="unverified")
    db.add(new_user)
    db.commit()
    cur_user = db.execute(select(User).where(User.email == user.email)).scalars().first()
    access_token = create_access_token(data={"sub": cur_user.uid})
    return {"access_token": access_token, "token_type": "bearer", "message": "User created successfully"}

@router.post("/signin")
# def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
async def login(request: Request, form_data: CreateUser, csrf_protect: CsrfProtect = Depends(), db: Session = Depends(get_db)):
    await csrf_protect.validate_csrf(request)
    user = db.query(User).filter(User.email == form_data.email).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    cur_user = db.execute(select(User).where(User.email == user.email)).scalars().first()
    access_token = create_access_token(data={"sub": cur_user.uid})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/signin_backend")
def login_swagger(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    access_token = create_access_token(data={"sub": str(user.uid)})
    return {"access_token": access_token, "token_type": "bearer"}

# --- SSO --- #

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
    user = db.query(User).filter(User.email == google_user.email).first()

    if not user:
        # Auto-register the user if they don't exist
        # set a dummy password since they use SSO
        random_password = get_password_hash(''.join(secrets.choice(string.ascii_uppercase + string.digits) for i in range(16)))
        new_user = User(
            email=google_user.email, 
            hashed_password=random_password,
            cmu_email=None,
            google_calendar_id=create_google_cal_id(google_user.email),
            role="unverified"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        user = new_user

    # Create your JWT token for the user
    cur_user = db.execute(select(User).where(User.email == user.email)).scalars().first()
    access_token = create_access_token(data={"sub": cur_user.uid})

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


    gmail_identifier = github_user.email
    user = db.query(User).filter(User.email == gmail_identifier).first()

    if not user:
        random_password = get_password_hash(''.join(secrets.choice(string.ascii_letters + string.digits) for i in range(16)))

        new_user = User(
            email=github_user.email, 
            hashed_password=random_password,
            google_calendar_id=create_google_cal_id(github_user.email),
            cmu_email=None,
            role="unverified"
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        user = new_user

    cur_user = db.execute(select(User).where(User.email == user.email)).scalars().first()
    access_token = create_access_token(data={"sub": cur_user.uid})
    
    # Redirect back to Vue frontend
    return RedirectResponse(url=f"{settings.BASE_FRONTEND_URL}/signin?token={access_token}")

# --- mail --- #
#@router.post('/send_mail_otp')
async def send_email_otp(emails : EmailModel, otp : str):
    emails = emails.addresses
    html = f"<div><h2>CS-Room OTP</h2><h3>{otp}</h3><p>expired in {settings.OTP_EXPIRE_MINUTES} minutes</p></div>"
    message = create_msg(recipients=emails, subject="csRoom OTP", body=html)
    try:
        await mailService.send_message(message)
    except (ConnectionError, SMTPRecipientsRefused, Exception) as e:
        raise HTTPException(status_code=400, detail=e)
    return {"message" : "Email sent successfully!"}

@router.post('/auth/request-otp')
async def request_otp(request: Request, formEmail: cmuMailModel, csrf_protect: CsrfProtect = Depends(), db: Session = Depends(get_db)):
    await csrf_protect.validate_csrf(request)

    # Check if a user with this username/identifier exists first 
    # (Or check if this CMU email is already linked elsewhere)
    user = db.query(User).filter(User.cmu_email == formEmail.cmu_email).first()
    if user: raise HTTPException(status_code=404, detail="Email already registered in our system")

    otp = ''.join(secrets.choice(string.ascii_letters + string.digits) for i in range(6))
    otp_hash = get_password_hash(otp)
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)
    otpToken = jwt.encode({"cmu_email": formEmail.cmu_email, "otp_hash": otp_hash, "exp": expire}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    await send_email_otp(EmailModel(addresses=[formEmail.cmu_email]), otp)
    return {"message" : "OTP sent", "otpToken": otpToken}

@router.post('/auth/verify-otp')

async def verity_otp(request: Request, otpData: otpModel, csrf_protect: CsrfProtect = Depends(), currentUser: User = Depends(get_current_user), db: Session = Depends(get_db)):
    await csrf_protect.validate_csrf(request)

    try:
        payload = jwt.decode(otpData.otpToken, settings.SECRET_KEY, algorithms=settings.ALGORITHM)
        cmu_email = payload["cmu_email"]
        otp_hash = payload["otp_hash"]
    except ExpiredSignatureError:
        raise HTTPException(status_code=400, detail="OTP Token has expired")
    except JWTError:
        raise HTTPException(400, "Invalid or expired token")

    # hash check
    if not verify_password(otpData.otp, otp_hash):
        raise HTTPException(400, "Invalid OTP")

    # Check if this email is already taken by ANOTHER user
    existing_user = db.query(User).filter(User.cmu_email == cmu_email).first()
    if existing_user and existing_user.uid != currentUser.uid:
        raise HTTPException(status_code=400, detail="This CMU email is already linked to another account")

    # TODO add admin check
    mailPrefix = cmu_email.split("@")[0]
    if("_" in mailPrefix):
        currentUser.role = "user"
    elif("." in mailPrefix):
        currentUser.role = "professor"
    #elif(cmu_email in adminList):
    #    user.role = "adim"

    currentUser.cmu_email = cmu_email
    db.commit()
    db.refresh(currentUser) # Sync object with DB
    return {"message" : "cmu_email verification success", "role" : currentUser.role}
