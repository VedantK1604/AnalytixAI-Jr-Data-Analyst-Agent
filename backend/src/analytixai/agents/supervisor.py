"""LangGraph Supervisor - Final Robust Version."""

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from analytixai.agents.state import AgentState
from analytixai.agents.schemas import SupervisorDecision
from analytixai.agents.data_retrieval import data_retrieval_node
from analytixai.agents.visualization import visualization_node
from analytixai.agents.data_cleaning import data_cleaning_node
from analytixai.services.llm_service import llm_service
from analytixai.core.logging import logger


async def supervisor_node(state: AgentState) -> AgentState:
    system_prompt = """
    You are the Supervisor Agent for AnalytixAI.
    Decide the best next action considering data quality.
    """
    user_input = state["messages"][-1]["content"]
    data_context = f"Current data_id: {state.get('data_id', 'None')}"

    structured_llm = llm_service.llm.with_structured_output(SupervisorDecision)

    try:
        decision: SupervisorDecision = await structured_llm.ainvoke([
            HumanMessage(content=system_prompt),
            HumanMessage(content=f"User query: {user_input}\n{data_context}")
        ])

        state["next_action"] = decision.next_action
        state["output_type"] = decision.output_type
        logger.info("Supervisor decision", extra=decision.model_dump())

    except Exception:
        state["next_action"] = "final_answer"
        state["output_type"] = "table_graphs"

    return state


async def final_answer_node(state: AgentState) -> AgentState:
    """Final answer node - merges all results properly."""
    if not state.get("final_response") or state["final_response"] is None:
        state["final_response"] = {"message": "I have processed your request."}

    # Ensure visualizations are carried forward
    if "visualizations" not in state["final_response"] or state["final_response"]["visualizations"] is None:
        state["final_response"]["visualizations"] = []

    logger.info("Final answer node executed", extra={
        "has_visualizations": len(state["final_response"].get("visualizations", [])) > 0
    })
    
    return state


def route_after_supervisor(state: AgentState) -> str:
    next_action = state.get("next_action")
    if next_action == "data_retrieval":
        return "data_retrieval"
    if next_action == "cleaning":
        return "cleaning"
    if next_action in ["visualization", "analysis"] or state.get("output_type") == "table_graphs":
        return "visualization"
    return "final_answer"


def build_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("data_retrieval", data_retrieval_node)
    workflow.add_node("cleaning", data_cleaning_node)
    workflow.add_node("visualization", visualization_node)
    workflow.add_node("final_answer", final_answer_node)
    
    workflow.set_entry_point("supervisor")
    
    workflow.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "data_retrieval": "data_retrieval",
            "cleaning": "cleaning",
            "visualization": "visualization",
            "final_answer": "final_answer"
        }
    )
    
    workflow.add_edge("data_retrieval", "cleaning")
    workflow.add_edge("cleaning", "visualization")
    workflow.add_edge("visualization", "final_answer")
    workflow.add_edge("final_answer", END)
    
    return workflow.compile()


graph = build_graph()
