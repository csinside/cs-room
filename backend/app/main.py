from fastapi import FastAPI 
from fastapi.middleware.cors import CORSMiddleware 
from routers import users

app = FastAPI()

app.include_router(users.router)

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

@app.get("/")
def root():
    return {"message": "This message is from FastAPI Na"}
