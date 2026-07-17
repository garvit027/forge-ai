from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.models import Workspace
from app.presentation.api.deps import get_current_workspace

router = APIRouter()

class APIKeyUpdate(BaseModel):
    provider: str
    api_key: str

@router.patch("/{workspace_id}/keys")
def update_api_key(
    workspace_id: str,
    key_update: APIKeyUpdate,
    x_workspace_id: str = Header(...),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db)
):
    if workspace_id != x_workspace_id or workspace.id != workspace_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this workspace")
        
    # Store the API key in the JSON dictionary
    current_keys = workspace.api_keys or {}
    current_keys[key_update.provider] = key_update.api_key
    
    # SQLAlchemy requires us to flag the JSON column as modified
    from sqlalchemy.orm.attributes import flag_modified
    workspace.api_keys = current_keys
    flag_modified(workspace, "api_keys")
    
    db.commit()
    
    return {"status": "success", "message": f"API key for {key_update.provider} updated"}
