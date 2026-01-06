# main.py
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Literal, Optional, List
import db  # our DB helper created earlier


app = FastAPI(title="SmritiTrack API", version="0.1")

class HabitIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    target: Optional[int] = Field(1, ge=1, le=100)

class HabitOut(BaseModel):
    id: int
    name: str
    target: int
    streak: int
    last_miss_days: int
    completion_rate: float
    created_at: str

@app.get("/")
def read_root():
    return {"message": "SmritiTrack backend is running 🚀"}

@app.post("/habits", response_model=HabitOut, status_code=201)
def create_habit(h: HabitIn):
    created = db.create_habit(name=h.name.strip(), target=h.target)
    if not created:
        raise HTTPException(status_code=500, detail="Failed to create habit")
    return created

@app.get("/habits", response_model=List[HabitOut])
def get_habits( sort: Literal["newest","oldest"]="newest"):
    
    """
    Return habits ordered by created_at.
    sort: 'newest' (default) or 'oldest'
    """
    
    order = "DESC" if sort.lower() == "newest" else "ASC"
    return db.list_habits(order=order)


@app.get("/habits/{habit_id}", response_model=HabitOut)
def get_habit(habit_id: int):
    record = db.get_habit(habit_id)
    if not record:
        raise HTTPException(status_code=404, detail="Habit not found")
    return record


@app.post("/habits/{habit_id}/tick", response_model = HabitOut)
def tick_habit(habit_id:int):
    updated= db.log_completion(habit_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Habit not found ")
    return updated
