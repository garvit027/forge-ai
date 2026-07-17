import json
import logging
from typing import Dict, Any, List
from app.domain.agent import BaseAgent
from app.infrastructure.llm import LLMAdapter
from app.application.memory import memory_manager

logger = logging.getLogger(__name__)

class PlanningAgent(BaseAgent):
    def __init__(self, agent_id: str, project_id: str):
        super().__init__(
            agent_id=agent_id,
            name="CEO/Planning Agent",
            role="Project Architect and Planner",
            capabilities=["task_breakdown", "architecture_design", "milestone_planning"]
        )
        self.project_id = project_id
        self.llm = LLMAdapter()

    async def execute_task(self, task_description: str, context: Dict[str, Any]) -> str:
        logger.info(f"Planning Agent {self.agent_id} starting task: {task_description}")
        
        # 1. Check Long-term memory for relevant past context
        memories = await memory_manager.search_memory(self.project_id, task_description)
        memory_context = "\n".join([m['content'] for m in memories])

        messages = [
            {"role": "system", "content": (
                "You are the CEO and Planning Agent. Your job is to take a high-level "
                "software goal and break it down into Milestones, Epics, Stories, and Tasks. "
                "Output your response strictly as JSON with the structure: "
                "{'milestones': [{'name': '...', 'tasks': [{'title': '...', 'description': '...'}]}]}."
            )},
            {"role": "user", "content": f"Context:\n{memory_context}\n\nGoal: {task_description}"}
        ]

        # 2. Ask LLM to generate the plan in JSON
        plan_json = await self.llm.generate_json(messages)
        
        # 3. Store the generated plan in memory
        await memory_manager.store_memory(
            agent_id=self.agent_id,
            project_id=self.project_id,
            content=json.dumps(plan_json),
            metadata={"type": "project_plan"}
        )

        return json.dumps(plan_json, indent=2)

    def reflect(self, result: str) -> bool:
        """
        Planning Agent Reflection: 
        Ensure the output is valid JSON and contains 'milestones'.
        """
        try:
            data = json.loads(result)
            if "milestones" in data and isinstance(data["milestones"], list):
                if len(data["milestones"]) > 0:
                    return True
        except json.JSONDecodeError:
            pass
        logger.warning("PlanningAgent reflection failed: invalid JSON or missing milestones.")
        return False
