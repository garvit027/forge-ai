import json
import logging
from typing import Dict, Any
from app.infrastructure.llm import LLMAdapter
from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Task, ExecutionLog, MemoryVector, Milestone, Project, Agent
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

async def planning_node(state: Dict[str, Any]) -> Dict[str, Any]:
    project_id = state.get("project_id")
    workspace_id = state.get("workspace_id")
    original_prompt = state.get("original_prompt")
    broadcast = state.get("broadcast_func")
    
    db = SessionLocal()
    planner = db.query(Agent).filter_by(workspace_id=workspace_id, role="Planner").first()
    planner_id = planner.id if planner else None

    if broadcast:
        broadcast(project_id, "AGENT_SPAWNED", {
            "node_id": "agent-ceo",
            "agent_name": planner.name if planner else "CEO Agent",
            "role": "Planner",
            "status": "running"
        })
        broadcast(project_id, "LOG_EMITTED", {
            "agent": "CEO Agent",
            "message": f"Analyzing project requirements: '{original_prompt}'"
        })

    api_key = state.get("api_key")
    llm = LLMAdapter(model_name="gpt-4-turbo", api_key=api_key)
    
    messages = [
        {"role": "system", "content": "You are a software architect. Break down the user's project description into a JSON array of technical tasks. Return ONLY a JSON object with a 'tasks' key containing the array of strings."},
        {"role": "user", "content": original_prompt}
    ]

    try:
        if broadcast:
            broadcast(project_id, "LOG_EMITTED", {
                "agent": "CEO Agent",
                "message": "Calling LLM to generate execution plan..."
            })
            
        result = await llm.generate_json(messages)
        tasks = result.get("tasks", ["Setup basic project structure."])
        token_usage = 1500 # mock token usage for planner
    except Exception as e:
        logger.error(f"LLM failure in planning_node: {e}")
        tasks = ["Setup basic project structure.", "Develop core logic.", "Write tests."]
        token_usage = 500
        
    # Save to database
    milestone = db.query(Milestone).filter_by(project_id=project_id).first()
    if not milestone:
        milestone = Milestone(project_id=project_id, name="Auto-generated Milestone", status="in_progress")
        db.add(milestone)
        db.commit()
        db.refresh(milestone)
        
    db_tasks = []
    for task_desc in tasks:
        task = Task(milestone_id=milestone.id, title=task_desc, status="todo", assignee_agent_id=planner_id)
        db.add(task)
        db_tasks.append(task)
    db.commit()
    
    # Save memory vector for planning context
    if planner_id:
        mem = MemoryVector(
            agent_id=planner_id,
            workspace_id=workspace_id,
            content=f"Planning for project '{original_prompt}': Generated {len(tasks)} tasks.",
            metadata_json={"type": "Design Decision"},
            created_at=datetime.now(timezone.utc)
        )
        db.add(mem)
        db.commit()
        
    db.close()
        
    if broadcast:
        broadcast(project_id, "LOG_EMITTED", {
            "agent": "CEO Agent",
            "message": f"Generated {len(tasks)} tasks and saved to database."
        })
        broadcast(project_id, "AGENT_STATUS_CHANGED", {
            "node_id": "agent-ceo",
            "status": "completed"
        })

    # Pass db_tasks info down if needed, but for now just passing strings is fine for the execution node
    return {"tasks": tasks, "current_task_index": 0}

from app.domain.workspace_manager import WorkspaceManager

async def execution_node(state: Dict[str, Any]) -> Dict[str, Any]:
    project_id = state.get("project_id")
    workspace_id = state.get("workspace_id")
    tasks = state.get("tasks", [])
    broadcast = state.get("broadcast_func")
    
    if not tasks:
        return {}
        
    workspace = WorkspaceManager(project_id)
    
    db = SessionLocal()
    executor = db.query(Agent).filter_by(workspace_id=workspace_id, role="Executor").first()
    executor_id = executor.id if executor else None
        
    if broadcast:
        broadcast(project_id, "AGENT_SPAWNED", {
            "node_id": "agent-worker",
            "agent_name": executor.name if executor else "Developer Agent",
            "role": "Worker",
            "status": "running"
        })
        broadcast(project_id, "EDGE_CREATED", {
            "source": "agent-ceo",
            "target": "agent-worker",
            "label": "delegates to"
        })
        
    api_key = state.get("api_key")
    llm = LLMAdapter(model_name="gpt-4-turbo", api_key=api_key)
    
    system_prompt = """You are an autonomous software developer.
    You will be given a task. You must write code to accomplish the task.
    Return a JSON object containing a 'files' array. 
    Each element in 'files' must be an object with 'path' (relative file path) and 'content' (the exact file content as a string).
    If you don't need to write any files, return an empty array for 'files'.
    Also include a 'summary' string explaining what you did.
    Example output format:
    {
      "summary": "I created the index.html file",
      "files": [
        { "path": "index.html", "content": "<html><body>Hello World</body></html>" }
      ]
    }
    """

    for idx, task_desc in enumerate(tasks):
        if broadcast:
            broadcast(project_id, "LOG_EMITTED", {
                "agent": executor.name if executor else "Developer Agent",
                "message": f"Executing Task {idx+1}/{len(tasks)}: {task_desc}"
            })
            
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Task: {task_desc}"}
        ]
        
        # Find DB task
        db_task = db.query(Task).join(Milestone).filter(
            Milestone.project_id == project_id, 
            Task.title == task_desc
        ).first()
        if db_task:
            db_task.status = "in_progress"
            db_task.assignee_agent_id = executor_id
            db.commit()
        
        try:
            result = await llm.generate_json(messages)
            summary = result.get("summary", "Task executed.")
            files = result.get("files", [])
            token_usage = 2500 # Mock token usage for execution
            
            written_paths = []
            # Execute tool calls
            for f in files:
                path = f.get("path")
                content = f.get("content")
                if path and content is not None:
                    workspace.write_file(path, content)
                    written_paths.append(path)
                    if broadcast:
                        broadcast(project_id, "LOG_EMITTED", {
                            "agent": executor.name if executor else "Developer Agent",
                            "message": f"Wrote file: {path}"
                        })
            
            if db_task:
                db_task.status = "done"
                db.commit()
                
            if executor_id and db_task:
                log = ExecutionLog(task_id=db_task.id, agent_id=executor_id, action="code_generation", result=summary, token_usage=token_usage)
                db.add(log)
                
                mem = MemoryVector(
                    agent_id=executor_id,
                    workspace_id=workspace_id,
                    content=f"Task: {task_desc}\nSummary: {summary}\nModified files: {', '.join(written_paths)}",
                    metadata_json={"type": "Code Snippet"},
                    created_at=datetime.now(timezone.utc)
                )
                db.add(mem)
                db.commit()
            
            if broadcast:
                broadcast(project_id, "LOG_EMITTED", {
                    "agent": executor.name if executor else "Developer Agent",
                    "message": f"Result: {summary}"
                })
        except Exception as e:
            logger.error(f"LLM failure in execution_node: {e}")
            if db_task:
                db_task.status = "failed"
                db.commit()
            if broadcast:
                broadcast(project_id, "LOG_EMITTED", {
                    "agent": executor.name if executor else "Developer Agent",
                    "message": f"Failed to execute task: {e}"
                })
                
    if broadcast:
        broadcast(project_id, "AGENT_STATUS_CHANGED", {
            "node_id": "agent-worker",
            "status": "completed"
        })
        broadcast(project_id, "LOG_EMITTED", {
            "agent": "System",
            "message": "LangGraph Orchestration complete."
        })
    
    db.close()
    return {"current_task_index": len(tasks)}
