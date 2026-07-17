from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import json

from app.infrastructure.database import get_db
from app.infrastructure.models import Workspace, MemoryVector, Agent

router = APIRouter(prefix="/workspaces", tags=["memory"])

class MemoryResponse(BaseModel):
    id: str
    type: str
    content: str
    relevance: float
    timestamp: str

    class Config:
        from_attributes = True

def format_time_ago(dt: datetime) -> str:
    now = datetime.utcnow()
    # Handle timezone awareness if necessary
    if dt.tzinfo:
        now = now.replace(tzinfo=dt.tzinfo)
    
    diff = now - dt
    if diff.total_seconds() < 60:
        return "Just now"
    elif diff.total_seconds() < 3600:
        return f"{int(diff.total_seconds() // 60)} mins ago"
    elif diff.total_seconds() < 86400:
        return f"{int(diff.total_seconds() // 3600)} hours ago"
    else:
        return f"{int(diff.total_seconds() // 86400)} days ago"

@router.get("/{workspace_id}/memory", response_model=List[MemoryResponse])
def get_workspace_memory(
    workspace_id: str, 
    search: Optional[str] = None, 
    filter_type: Optional[str] = "All",
    db: Session = Depends(get_db)
):
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
        
    query = db.query(MemoryVector).filter(MemoryVector.workspace_id == workspace_id)
    
    # In a real vector DB, we would do a semantic search here using the embedding column
    # For now, we will do a basic text search
    if search:
        query = query.filter(MemoryVector.content.ilike(f"%{search}%"))
        
    if filter_type and filter_type != "All":
        # The frontend sends "Code", "Decisions", "Context". We stored this in metadata_json
        # E.g. {"type": "Code Snippet"}
        # For simplicity in this demo, we'll just check content for keywords if it's not proper JSON
        if filter_type == "Code":
            query = query.filter(MemoryVector.metadata_json['type'].astext == 'Code Snippet')
        elif filter_type == "Decisions":
            query = query.filter(MemoryVector.metadata_json['type'].astext == 'Design Decision')
        elif filter_type == "Context":
            query = query.filter(MemoryVector.metadata_json['type'].astext == 'Task Context')

    memories = query.order_by(desc(MemoryVector.created_at)).limit(50).all()
    
    result = []
    for mem in memories:
        # Determine relevance (mocked if no actual vector search is performed)
        relevance = 0.95 if search and search.lower() in mem.content.lower() else 0.75
        
        mem_type = "Context"
        if isinstance(mem.metadata_json, dict) and "type" in mem.metadata_json:
            mem_type = mem.metadata_json["type"]
            
        result.append(MemoryResponse(
            id=mem.id,
            type=mem_type,
            content=mem.content[:200] + "..." if len(mem.content) > 200 else mem.content,
            relevance=relevance,
            timestamp=format_time_ago(mem.created_at)
        ))
        
    return result
