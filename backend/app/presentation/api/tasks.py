from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.infrastructure.database import get_db
from app.infrastructure.models import Task, Milestone

router = APIRouter()

class TaskCreate(BaseModel):
    milestone_id: str
    title: str
    description: str | None = None
    assignee_agent_id: str | None = None
    dependencies: list = []

class TaskResponse(BaseModel):
    id: str
    milestone_id: str
    title: str
    description: str | None
    status: str
    assignee_agent_id: str | None
    dependencies: list

    class Config:
        orm_mode = True

@router.post("/", response_model=TaskResponse)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    milestone = db.query(Milestone).filter(Milestone.id == task.milestone_id).first()
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
        
    db_task = Task(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.get("/milestone/{milestone_id}", response_model=List[TaskResponse])
def get_tasks_by_milestone(milestone_id: str, db: Session = Depends(get_db)):
    tasks = db.query(Task).filter(Task.milestone_id == milestone_id).all()
    return tasks
