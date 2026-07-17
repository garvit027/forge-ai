from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from pydantic import BaseModel

from app.infrastructure.database import get_db
from app.infrastructure.models import Workspace, Agent, Task

router = APIRouter(prefix="/workspaces", tags=["agents"])

class AgentResponse(BaseModel):
    id: str
    name: str
    type: str # frontend uses type
    status: str
    tasks: int
    uptime: str

    class Config:
        from_attributes = True

@router.get("/{workspace_id}/agents", response_model=List[AgentResponse])
def get_workspace_agents(workspace_id: str, db: Session = Depends(get_db)):
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
        
    agents = db.query(Agent).filter(Agent.workspace_id == workspace_id).all()
    
    result = []
    for agent in agents:
        tasks_count = db.query(func.count(Task.id)).filter(Task.assignee_agent_id == agent.id).scalar()
        
        result.append(AgentResponse(
            id=agent.id,
            name=agent.name,
            type=agent.role,
            status=agent.status,
            tasks=tasks_count,
            uptime="1h 0m"
        ))
        
    return result

class AgentCreate(BaseModel):
    name: str
    role: str
    capabilities: List[str] = []

@router.post("/{workspace_id}/agents", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
def create_workspace_agent(workspace_id: str, payload: AgentCreate, db: Session = Depends(get_db)):
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
        
    new_agent = Agent(
        workspace_id=workspace_id,
        name=payload.name,
        role=payload.role,
        capabilities=payload.capabilities,
        status="idle"
    )
    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)
    
    return AgentResponse(
        id=new_agent.id,
        name=new_agent.name,
        type=new_agent.role,
        status=new_agent.status,
        tasks=0,
        uptime="0h 0m"
    )
