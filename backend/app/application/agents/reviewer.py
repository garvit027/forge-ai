import logging
from typing import Dict, Any
from app.domain.agent import BaseAgent
from app.infrastructure.llm import LLMAdapter
from app.application.memory import memory_manager

logger = logging.getLogger(__name__)

class ReviewerAgent(BaseAgent):
    def __init__(self, agent_id: str, project_id: str):
        super().__init__(
            agent_id=agent_id,
            name="Reviewer Agent",
            role="Code Reviewer and Quality Assurance",
            capabilities=["code_review", "security_analysis", "optimization"]
        )
        self.project_id = project_id
        self.llm = LLMAdapter()

    async def execute_task(self, task_description: str, context: Dict[str, Any]) -> str:
        logger.info(f"Reviewer Agent {self.agent_id} starting review: {task_description}")
        
        code_to_review = context.get("code", "")
        
        messages = [
            {"role": "system", "content": (
                "You are an expert Code Reviewer. Review the provided code for bugs, "
                "security vulnerabilities, SOLID principles, and performance issues. "
                "If the code is perfect, output 'APPROVED'. Otherwise, output the corrected code "
                "along with an explanation of what you fixed."
            )},
            {"role": "user", "content": f"Task: {task_description}\n\nCode to review:\n{code_to_review}"}
        ]

        review_output = await self.llm.generate_response(messages)
        
        await memory_manager.store_memory(
            agent_id=self.agent_id,
            project_id=self.project_id,
            content=f"Review for {task_description}:\n{review_output}",
            metadata={"type": "code_review"}
        )

        return review_output

    def reflect(self, result: str) -> bool:
        """
        Reviewer Agent Reflection:
        Check if it explicitly approved or provided feedback/code.
        """
        if "APPROVED" not in result and "```" not in result:
            logger.warning("ReviewerAgent reflection failed: Output must be 'APPROVED' or contain corrected code.")
            return False
        return True
