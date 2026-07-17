import os
import sys
from datetime import datetime, timezone, timedelta

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Workspace, Agent, Project, Milestone, Task, ExecutionLog, MemoryVector

def seed_data():
    db = SessionLocal()
    
    # Get the first workspace
    workspace = db.query(Workspace).first()
    if not workspace:
        print("No workspace found. Please start the frontend and log in once to create a workspace.")
        return
        
    print(f"Seeding data for workspace: {workspace.name} (ID: {workspace.id})")
    
    # Check if agents exist, if not create them
    planner = db.query(Agent).filter_by(workspace_id=workspace.id, role="Planner").first()
    if not planner:
        planner = Agent(
            workspace_id=workspace.id,
            name="CEO Planner",
            role="Planner",
            status="idle",
            capabilities=["planning", "delegation", "code_review"]
        )
        db.add(planner)
        
    executor = db.query(Agent).filter_by(workspace_id=workspace.id, role="Executor").first()
    if not executor:
        executor = Agent(
            workspace_id=workspace.id,
            name="Lead Developer",
            role="Executor",
            status="idle",
            capabilities=["python", "react", "bash"]
        )
        db.add(executor)
        
    db.commit()
    print("Agents seeded.")
    
    # Seed a dummy project if none exist
    project = db.query(Project).filter_by(workspace_id=workspace.id).first()
    if not project:
        project = Project(
            workspace_id=workspace.id,
            name="E-commerce Backend Service",
            description="Build a robust API for handling orders and inventory.",
            status="completed"
        )
        db.add(project)
        db.commit()
        
        milestone = Milestone(
            project_id=project.id,
            name="Initial Setup & Auth",
            status="completed",
            order=1
        )
        db.add(milestone)
        db.commit()
        
        # Tasks
        task1 = Task(milestone_id=milestone.id, title="Setup FastAPI scaffolding", status="done", assignee_agent_id=executor.id)
        task2 = Task(milestone_id=milestone.id, title="Implement JWT Authentication", status="done", assignee_agent_id=executor.id)
        task3 = Task(milestone_id=milestone.id, title="Database Schema for Users", status="done", assignee_agent_id=planner.id)
        db.add_all([task1, task2, task3])
        db.commit()
        
        # Logs
        log1 = ExecutionLog(task_id=task1.id, agent_id=executor.id, action="file_generation", token_usage=1500)
        log2 = ExecutionLog(task_id=task2.id, agent_id=executor.id, action="code_review", token_usage=3200)
        log3 = ExecutionLog(task_id=task3.id, agent_id=planner.id, action="planning", token_usage=800)
        db.add_all([log1, log2, log3])
        db.commit()
        print("Project and tasks seeded.")

    # Seed some memory vectors
    memory_count = db.query(MemoryVector).filter_by(workspace_id=workspace.id).count()
    if memory_count == 0:
        mem1 = MemoryVector(
            agent_id=planner.id,
            workspace_id=workspace.id,
            content="We decided to use FastAPI for the backend because it offers excellent asynchronous support and automatic OpenAPI documentation. This will speed up our API development.",
            metadata_json={"type": "Design Decision"},
            created_at=datetime.now(timezone.utc) - timedelta(hours=2)
        )
        mem2 = MemoryVector(
            agent_id=executor.id,
            workspace_id=workspace.id,
            content="def verify_password(plain_password, hashed_password):\n    return pwd_context.verify(plain_password, hashed_password)",
            metadata_json={"type": "Code Snippet"},
            created_at=datetime.now(timezone.utc) - timedelta(minutes=45)
        )
        mem3 = MemoryVector(
            agent_id=planner.id,
            workspace_id=workspace.id,
            content="User requested that we implement role-based access control. The CEO agent must plan the DB schema for this.",
            metadata_json={"type": "Task Context"},
            created_at=datetime.now(timezone.utc) - timedelta(minutes=5)
        )
        db.add_all([mem1, mem2, mem3])
        db.commit()
        print("Memory vectors seeded.")

    print("Seeding complete!")

if __name__ == "__main__":
    seed_data()
