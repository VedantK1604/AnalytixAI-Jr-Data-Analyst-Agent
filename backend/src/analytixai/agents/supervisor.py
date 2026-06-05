"""LangGraph Supervisor with proper routing."""

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from analytixai.agents.state import AgentState
from analytixai.agents.schemas import SupervisorDecision
from analytixai.agents.data_retrieval import data_retrieval_node
from analytixai.services.llm_service import llm_service
from analytixai.core.logging import logger


async def supervisor_node(state: AgentState) -> AgentState:
    """Supervisor decides next action using structured output."""
    
    system_prompt = """
    You are the Supervisor Agent for AnalytixAI.
    Your job is to analyze the user request and choose the best next action.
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

    except Exception as e:
        logger.error("Supervisor failed", exc_info=True)
        state["next_action"] = "final_answer"
        state["output_type"] = "table_graphs"

    return state


async def final_answer_node(state: AgentState) -> AgentState:
    """Final answer node."""
    if "final_response" not in state or not state["final_response"]:
        state["final_response"] = {
            "message": "I have processed your request. (No specific action taken yet)"
        }
    return state


def route_after_supervisor(state: AgentState) -> str:
    """Route based on supervisor decision."""
    next_action = state.get("next_action")
    if next_action == "data_retrieval":
        return "data_retrieval"
    return "final_answer"


def build_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("data_retrieval", data_retrieval_node)
    workflow.add_node("final_answer", final_answer_node)
    
    workflow.set_entry_point("supervisor")
    
    workflow.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "data_retrieval": "data_retrieval",
            "final_answer": "final_answer"
        }
    )
    
    workflow.add_edge("data_retrieval", "final_answer")
    workflow.add_edge("final_answer", END)
    
    return workflow.compile()


graph = build_graph()
