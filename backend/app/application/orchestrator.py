import logging
from typing import Dict, Any
from app.domain.agent import AgentMessage
from app.presentation.websocket import manager
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self):
        self.active_agents = {} # Tracks agent state

    async def route_message(self, message: AgentMessage):
        """
        Routes messages between agents and broadcasts to websocket.
        """
        message.timestamp = datetime.now(timezone.utc).isoformat()
        
        # 1. Log message for analytics/audit
        logger.info(f"Routing message from {message.sender_id} to {message.receiver_id} of type {message.type}")
        
        # 2. Broadcast to UI for live execution visualization
        # In a real setup, we'd look up the project_id associated with the sender
        # For simplicity, assuming a global broadcast for now, or passing project_id in payload
        project_id = message.payload.get("project_id", "default_project")
        await manager.broadcast(project_id, message.dict())

        # 3. Handle message logic based on type
        if message.type == "TASK_DELEGATION":
            # trigger celery task for target agent
            self._handle_delegation(message)
        elif message.type == "PROGRESS_UPDATE":
            pass # Handled by broadcast
        elif message.type == "FAILURE_REPORT":
            self._handle_failure(message)
            
    def _handle_delegation(self, message: AgentMessage):
        # Trigger Celery worker to start execution for the assigned agent
        logger.info(f"Delegating task to agent {message.receiver_id}")
        
    def _handle_failure(self, message: AgentMessage):
        # Invoke Retry System / Debugger Agent
        logger.error(f"Handling failure from {message.sender_id}: {message.payload}")
        
orchestrator = Orchestrator()
