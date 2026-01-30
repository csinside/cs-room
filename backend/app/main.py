from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel
import bcrypt

from .database import SessionLocal, get_db, engine
from .models import User
from . import models 
from .config import settings
models.Base.metadata.create_all(bind=engine)
from routers import users

app = FastAPI()

app.include_router(users.router)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
origins = [
    "http://localhost:8080"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_password_hash(password: str) -> str:
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_byte_enc = plain_password.encode('utf-8')
    hashed_password_byte_enc = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_byte_enc, hashed_password_byte_enc)

class CreateUser(BaseModel):
    username: str
    password: str

def get_user_by_username(db: Session, user_name: str):
    return db.query(User).filter(User.username == user_name).first()

def create_user(db: Session, user: CreateUser):
    hashed_password = get_password_hash(user.password)
    db_user = User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    return "complete"

def authenticate_user(username: str, password: str, db: Session):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire}) 
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, [settings.ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=403, 
                detail="Token is Expired or Invalid",
                headers={"WWW-Authenticate": "Bearer"}
                )
        return payload
    except JWTError:
        raise HTTPException(status_code=403, detail="Token is Expired or Invalid")


@app.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(form_data.username, form_data.password, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect Username or Password",
            headers={"WWW-Authenticate": "Bearer"}
        )
        
    access_token_expire = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    access_token = create_access_token(
        data={"sub": user.username}, 
        expires_delta=access_token_expire
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/verify-token/{token}") # Added leading slash
async def verify_user_token(token: str):
    try:
        await get_current_user(token)
        return {"message" : "Token is valid"}
    except HTTPException:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.post("/register")
def register_user(user: CreateUser, db: Session = Depends(get_db)):
    db_user = get_user_by_username(db, user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="User already exist")
    return create_user(db, user)

@app.get("/test-auth")
async def test_auth(current_user: str = Depends(oauth2_scheme)):
    return {"message": "The lock icon should now be visible", "user": current_user}

@app.get("/")
def root():
    return {"message": "This message is from FastAPI Na"}
