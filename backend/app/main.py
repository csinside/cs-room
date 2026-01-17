from fastapi import FastAPI # type: ignore

app = FastAPI()

@app.get("/")
def root():
    print("Reloads 2")
    return {"message": "This message is from FastAPI Na"}
