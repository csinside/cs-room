from fastapi import APIRouter, Depends
from app.db.models import User
from app.authentication.users_handler import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get("/me")
async def read_user_me(current_user: User = Depends(get_current_user)):
    return current_user
