import uvicorn
from fastapi import FastAPI
from app.routers import users

app = FastAPI()

app.include_router(users.router)

@app.get("/")
def read_root():
    return {"Hello": "World"}

if __name__ == "__main__":
    # This replaces app.run() for FastAPI
    uvicorn.run("my_file:app", host="0.0.0.0", port=8000, reload=True)