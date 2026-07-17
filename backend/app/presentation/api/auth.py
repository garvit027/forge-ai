from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.models import User, Organization, Workspace, WorkspaceMember
from app.core.security import verify_password, get_password_hash, create_access_token
from pydantic import BaseModel
from typing import Any

router = APIRouter()

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str | None = None
    org_name: str | None = None
    org_id: str | None = None

class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict
    workspace_id: str

@router.post("/register", response_model=Token)
def register(user_in: UserCreate, db: Session = Depends(get_db)) -> Any:
    if not user_in.org_name and not user_in.org_id:
        raise HTTPException(status_code=400, detail="Either org_name or org_id must be provided")

    # Check if user exists
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists.",
        )
    
    # Create user
    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    if user_in.org_id:
        # Join existing organization's default workspace (for prototyping simplicity)
        org = db.query(Organization).filter(Organization.id == user_in.org_id).first()
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        workspace = db.query(Workspace).filter(Workspace.organization_id == org.id).first()
        if not workspace:
             raise HTTPException(status_code=404, detail="Organization has no workspaces")
             
        # Add user to workspace as member
        membership = WorkspaceMember(workspace_id=workspace.id, user_id=user.id, role="member")
        db.add(membership)
        db.commit()
    else:
        # Create Organization
        org = Organization(name=user_in.org_name, owner_id=user.id)
        db.add(org)
        db.commit()
        db.refresh(org)

        # Create default Workspace
        workspace = Workspace(name="Default Workspace", organization_id=org.id)
        db.add(workspace)
        db.commit()
        db.refresh(workspace)

        # Add user to workspace as admin
        membership = WorkspaceMember(workspace_id=workspace.id, user_id=user.id, role="admin")
        db.add(membership)
        db.commit()

    # Generate token
    access_token = create_access_token(data={"sub": user.id})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name},
        "workspace_id": workspace.id
    }


@router.post("/login", response_model=Token)
def login(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()) -> Any:
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    elif not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    # Get user's first workspace (for simplicity in prototype)
    membership = db.query(WorkspaceMember).filter(WorkspaceMember.user_id == user.id).first()
    if not membership:
        raise HTTPException(status_code=400, detail="User does not belong to any workspace")

    access_token = create_access_token(data={"sub": user.id})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name},
        "workspace_id": membership.workspace_id
    }
