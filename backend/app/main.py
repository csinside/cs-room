from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import (users, auth, admin, professor, room, reservation, google_cal)
from contextlib import asynccontextmanager
from .db.init_db import create_table
from app.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield


app = FastAPI(lifespan=lifespan)


#port 5173 for Vue(Vite)
#port 8080 for Vue(Vue Cli)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.BASE_FRONTEND_URL, settings.VITE_API_BASE_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router) # Route to authentication
app.include_router(reservation.router)# Route for reservation
app.include_router(users.router) # Route for users views
app.include_router(admin.router)# Route for admin
app.include_router(professor.router)# Route for professor
app.include_router(room.router)# Route for room
app.include_router(google_cal.router)# Route for google calendar


@app.get("/")
def root():
    return {"status": "online"}
