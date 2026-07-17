from celery import Celery
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

import json
import time
from app.infrastructure.redis_client import sync_redis_client

def broadcast_event(project_id: str, event_type: str, payload: dict):
    channel = f"project:{project_id}:events"
    message = json.dumps({"type": event_type, "payload": payload})
    sync_redis_client.publish(channel, message)
    logger.info(f"Published event {event_type} to {channel}")

import asyncio
from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Project, Workspace

@celery_app.task
def run_project_orchestration(project_id: str):
    logger.info(f"Starting LangGraph orchestration for project: {project_id}")
    
    # 1. Fetch project description from DB
    db = SessionLocal()
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        logger.error(f"Project {project_id} not found in DB.")
        db.close()
        return
        
    original_prompt = project.description or f"Build a {project.name}"
    
    # Get workspace API key
    workspace = db.query(Workspace).filter(Workspace.id == project.workspace_id).first()
    api_key = workspace.api_keys.get("openai") if workspace and workspace.api_keys else None
    
    db.close()
    
    # 2. Build the state graph
    graph = build_orchestration_graph()
    
    # 3. Create initial state
    initial_state = {
        "project_id": project_id,
        "workspace_id": project.workspace_id,
        "original_prompt": original_prompt,
        "tasks": [],
        "current_task_index": 0,
        "broadcast_func": broadcast_event,
        "api_key": api_key
    }
    
    # 4. Execute graph (Need asyncio loop since nodes are async)
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    # Since LangGraph `.ainvoke` is async, run it in the event loop
    final_state = loop.run_until_complete(graph.ainvoke(initial_state))
    
    logger.info(f"LangGraph orchestration finished for project {project_id}")
    return {"status": "success", "project_id": project_id, "tasks_generated": len(final_state.get("tasks", []))}
