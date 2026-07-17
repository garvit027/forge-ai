from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from app.domain.nodes import planning_node, execution_node

class AgentState(TypedDict):
    project_id: str
    original_prompt: str
    tasks: List[str]
    current_task_index: int
    broadcast_func: callable
    api_key: str | None

def build_orchestration_graph():
    # Initialize state graph
    workflow = StateGraph(AgentState)

    # Define nodes
    workflow.add_node("planner", planning_node)
    workflow.add_node("executor", execution_node)

    # Define edges
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "executor")

    # The executor decides if it's done or needs to loop (if we had a loop, we'd add conditional edges)
    # For this simple v1, we just plan -> execute all tasks in the executor -> END
    workflow.add_edge("executor", END)

    return workflow.compile()
