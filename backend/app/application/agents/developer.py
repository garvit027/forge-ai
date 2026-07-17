import logging
from typing import Dict, Any
from app.domain.agent import BaseAgent
from app.infrastructure.llm import LLMAdapter
from app.application.memory import memory_manager

logger = logging.getLogger(__name__)

class DeveloperAgent(BaseAgent):
    def __init__(self, agent_id: str, project_id: str, is_frontend: bool = False):
        role = "Frontend Developer" if is_frontend else "Backend Developer"
        super().__init__(
            agent_id=agent_id,
            name=f"{role} Agent",
            role=role,
            capabilities=["code_generation", "debugging", "unit_testing"]
        )
        self.project_id = project_id
        self.is_frontend = is_frontend
        self.llm = LLMAdapter()

    async def execute_task(self, task_description: str, context: Dict[str, Any]) -> str:
        logger.info(f"{self.name} {self.agent_id} starting task: {task_description}")
        
        # 1. Check memory for relevant code or architecture guidelines
        memories = await memory_manager.search_memory(self.project_id, task_description)
        memory_context = "\n".join([m['content'] for m in memories])

        messages = [
            {"role": "system", "content": (
                f"You are an expert {self.role}. Write clean, production-grade code. "
                "Output ONLY the code and necessary file paths. Do not use placeholder code."
            )},
            {"role": "user", "content": f"Context:\n{memory_context}\n\nTask: {task_description}\nDetails: {context}"}
        ]

        # 2. Generate code
        code_output = await self.llm.generate_response(messages)
        
        # 3. Store the generated code in memory for other agents to reference
        await memory_manager.store_memory(
            agent_id=self.agent_id,
            project_id=self.project_id,
            content=f"Task: {task_description}\nCode:\n{code_output}",
            metadata={"type": "code_generation", "is_frontend": self.is_frontend}
        )

        return code_output

    def reflect(self, result: str) -> bool:
        """
        Developer Agent Reflection:
        Check if the output contains actual code blocks (rudimentary check).
        """
        if "```" not in result and "class " not in result and "function" not in result and "import " not in result:
            logger.warning("DeveloperAgent reflection failed: No code structures found.")
            return False
        return True
