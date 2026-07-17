from typing import TypedDict, Annotated, Sequence
import operator
from langgraph.graph import StateGraph, END
from app.infrastructure.llm import LLMAdapter
from app.domain.agent import BaseAgent
import logging

logger = logging.getLogger(__name__)

class AgentState(TypedDict):
    messages: Annotated[Sequence[dict], operator.add]
    task_description: str
    context: dict
    next_step: str

def create_agent_workflow(agent: BaseAgent):
    """
    Creates a basic reflection loop for an agent using LangGraph.
    """
    llm = LLMAdapter()
    
    async def think(state: AgentState) -> dict:
        logger.info(f"Agent {agent.name} is thinking...")
        messages = [
            {"role": "system", "content": f"You are {agent.name}, a {agent.role}."},
            {"role": "user", "content": f"Task: {state['task_description']}\nContext: {state['context']}"}
        ]
        # Append history
        messages.extend(state['messages'])
        
        response = await llm.generate_response(messages)
        return {"messages": [{"role": "assistant", "content": response}]}
        
    async def reflect(state: AgentState) -> dict:
        last_message = state['messages'][-1]["content"]
        is_good = agent.reflect(last_message)
        return {"next_step": "end" if is_good else "retry"}

    # Define Graph
    workflow = StateGraph(AgentState)
    
    workflow.add_node("think", think)
    workflow.add_node("reflect", reflect)
    
    workflow.set_entry_point("think")
    workflow.add_edge("think", "reflect")
    
    workflow.add_conditional_edges(
        "reflect",
        lambda x: x["next_step"],
        {
            "end": END,
            "retry": "think"
        }
    )
    
    return workflow.compile()
