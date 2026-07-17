from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel

from app.infrastructure.database import get_db
from app.infrastructure.models import Workspace, Project, Task, ExecutionLog, Milestone

router = APIRouter(prefix="/workspaces", tags=["analytics"])

class AnalyticsResponse(BaseModel):
    totalProjects: int
    activeProjects: int
    completedProjects: int
    totalTasks: int
    completedTasks: int
    failedTasks: int
    totalTokensUsed: int
    clusterHealth: int

    class Config:
        from_attributes = True

@router.get("/{workspace_id}/analytics", response_model=AnalyticsResponse)
def get_workspace_analytics(workspace_id: str, db: Session = Depends(get_db)):
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
        
    # Projects metrics
    projects = db.query(Project).filter(Project.workspace_id == workspace_id).all()
    total_projects = len(projects)
    active_projects = sum(1 for p in projects if p.status in ["planning", "in_progress"])
    completed_projects = sum(1 for p in projects if p.status == "completed")
    
    # Tasks metrics (join via Milestone -> Project)
    project_ids = [p.id for p in projects]
    if project_ids:
        total_tasks = db.query(func.count(Task.id)).join(Task.milestone).filter(Milestone.project_id.in_(project_ids)).scalar() or 0
        completed_tasks = db.query(func.count(Task.id)).join(Task.milestone).filter(Milestone.project_id.in_(project_ids), Task.status == 'done').scalar() or 0
        failed_tasks = db.query(func.count(Task.id)).join(Task.milestone).filter(Milestone.project_id.in_(project_ids), Task.status == 'failed').scalar() or 0
        
        # Token usage (join ExecutionLog -> Task -> Milestone -> Project)
        # Using a simpler query for total token usage
        total_tokens_used = db.query(func.sum(ExecutionLog.token_usage)).join(ExecutionLog.task).join(Task.milestone).filter(Milestone.project_id.in_(project_ids)).scalar() or 0
    else:
        total_tasks = 0
        completed_tasks = 0
        failed_tasks = 0
        total_tokens_used = 0
        
    # Cluster health
    cluster_health = 100
    if total_tasks > 0 and failed_tasks > 0:
        error_rate = failed_tasks / total_tasks
        cluster_health = max(0, int(100 - (error_rate * 100)))
        
    return AnalyticsResponse(
        totalProjects=total_projects,
        activeProjects=active_projects,
        completedProjects=completed_projects,
        totalTasks=total_tasks,
        completedTasks=completed_tasks,
        failedTasks=failed_tasks,
        totalTokensUsed=total_tokens_used,
        clusterHealth=cluster_health
    )
