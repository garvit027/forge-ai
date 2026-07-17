from typing import Any, Dict, List, Optional
from pydantic import BaseModel
import uuid

class AgentMessage(BaseModel):
    message_id: str
    sender_id: str
    receiver_id: str
    type: str # TASK_DELEGATION, PROGRESS_UPDATE, DEPENDENCY_RESOLUTION, FAILURE_REPORT, APPROVAL_REQUEST
    payload: Dict[str, Any]
    timestamp: str

class BaseAgent:
    def __init__(self, agent_id: str, name: str, role: str, capabilities: List[str]):
        self.agent_id = agent_id
        self.name = name
        self.role = role
        self.capabilities = capabilities
        self.memory_context: List[str] = []

    def reflect(self, result: str) -> bool:
        """
        Evaluate output before returning it.
        Override in subclasses for specialized reflection.
        """
        # Default reflection: check if result is non-empty
        return len(result.strip()) > 0

    async def execute_task(self, task_description: str, context: Dict[str, Any]) -> str:
        """
        Execute the assigned task.
        Must be implemented by specialized agents.
        """
        raise NotImplementedError("Agents must implement execute_task")

    def create_message(self, receiver_id: str, msg_type: str, payload: Dict[str, Any]) -> AgentMessage:
        return AgentMessage(
            message_id=str(uuid.uuid4()),
            sender_id=self.agent_id,
            receiver_id=receiver_id,
            type=msg_type,
            payload=payload,
            timestamp="" # Set by orchestrator
        )
