from fastapi import FastAPI

from .notes import router as notes_router

app = FastAPI()
app.include_router(notes_router)

# API Routes

@app.get("/")
def read_root():
    return {"message": "Welcome to the REST API"}


@app.get("/items")
def get_items():
    return [
        {"item_id": 1, "name": "Double Espresso"},
        {"item_id": 2, "name": "Sleepless Night"},
        {"item_id": 3, "name": "Successful Git Push"},
    ]
