from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi_csrf_protect import CsrfProtect
from fastapi_csrf_protect.exceptions import CsrfProtectError

from routers import (users, auth, admin, professor, room, reservation, google_cal)
from contextlib import asynccontextmanager
from .db.init_db import create_table
from app.config import settings, CsrfSettings

@CsrfProtect.load_config
def get_csrf_config():
    return CsrfSettings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield


app = FastAPI(lifespan=lifespan)

@app.exception_handler(CsrfProtectError)
def csrf_protect_exception_handler(request: Request, exc: CsrfProtectError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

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

# POST, PUT, DELETE
@app.get("/api/csrf-token")
def get_csrf_token(csrf_protect: CsrfProtect = Depends()):
    csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
    response = JSONResponse(content={"csrf_token": csrf_token})
    csrf_protect.set_csrf_cookie(signed_token, response)
    return response
