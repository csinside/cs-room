from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from bcrypt import gensalt, hashpw, checkpw
from app.config import settings
from app.db.models import User
from sqlalchemy.orm import Session
from app.db.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/signin")

def get_password_hash(password: str) -> str:
    pwd_bytes = password.encode('utf-8')
    salt = gensalt()
    return hashpw(pwd_bytes, salt).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = db.query(User).filter(User.username == username).first()
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        user_data = {
            "username" : user.username,
            "cmu_email" : user.cmu_email,
            "role" : user.role,
        }
        return user
        return user_data
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    

