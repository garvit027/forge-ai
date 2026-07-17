from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.infrastructure.database import get_db
from app.infrastructure.models import Project, Workspace
from app.presentation.api.deps import get_current_workspace

router = APIRouter()

class ProjectCreate(BaseModel):
    name: str
    description: str | None = None

class ProjectResponse(BaseModel):
    id: str
    name: str
    description: str | None
    status: str
    workspace_id: str

    class Config:
        orm_mode = True
        from_attributes = True

def get_workspace(x_workspace_id: str = Header(...), db: Session = Depends(get_db)):
    # Note: Ideally this uses get_current_workspace which checks user access
    # but for simplicity, we pass workspace_id header and get_current_workspace takes it
    pass

from celery_worker import run_project_orchestration

@router.post("/", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate, 
    x_workspace_id: str = Header(...),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db)
):
    db_project = Project(
        name=project.name, 
        description=project.description,
        workspace_id=x_workspace_id
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    # Trigger orchestration task
    run_project_orchestration.delay(str(db_project.id))
    
    return db_project
@router.get("/", response_model=List[ProjectResponse])
def get_projects(
    skip: int = 0, 
    limit: int = 100, 
    x_workspace_id: str = Header(...),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db)
):
    projects = db.query(Project).filter(Project.workspace_id == x_workspace_id).offset(skip).limit(limit).all()
    return projects

from app.domain.workspace_manager import WorkspaceManager

@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: str, 
    x_workspace_id: str = Header(...),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id, Project.workspace_id == x_workspace_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.get("/{project_id}/files")
def get_project_files(
    project_id: str,
    x_workspace_id: str = Header(...),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db)
):
    # Verify project exists and belongs to workspace
    project = db.query(Project).filter(Project.id == project_id, Project.workspace_id == x_workspace_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    try:
        wm = WorkspaceManager(project_id)
        return {"files": wm.list_files()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{project_id}/files/content")
def get_project_file_content(
    project_id: str,
    path: str,
    x_workspace_id: str = Header(...),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id, Project.workspace_id == x_workspace_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    try:
        wm = WorkspaceManager(project_id)
        content = wm.read_file(path)
        return {"content": content}
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"File not found or unreadable: {str(e)}")
