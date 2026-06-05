"""LangGraph Supervisor Agent with structured output and routing."""

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from analytixai.agents.state import AgentState
from analytixai.agents.schemas import SupervisorDecision
from analytixai.services.llm_service import llm_service
from analytixai.core.logging import logger


async def supervisor_node(state: AgentState) -> AgentState:
    """Supervisor decides next action using structured output."""
    
    system_prompt = """
    You are the Supervisor Agent for AnalytixAI.
    Analyze the user request and decide the best next action.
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
        state["final_response"] = {
            "reasoning": decision.reasoning,
            "confidence": decision.confidence
        }

        logger.info("Supervisor made structured decision", extra=decision.model_dump())

    except Exception as e:
        logger.error("Structured output failed", exc_info=True)
        state["next_action"] = "final_answer"
        state["output_type"] = "table_graphs"

    return state


async def final_answer_node(state: AgentState) -> AgentState:
    """Generate final response to user."""
    # For now, simple response. Will be enhanced with other agents later.
    state["final_response"] = {
        "message": f"Processed request with action: {state.get('next_action')} and output type: {state.get('output_type')}"
    }
    return state


def build_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("final_answer", final_answer_node)
    
    workflow.set_entry_point("supervisor")
    
    # Conditional routing
    def route_after_supervisor(state: AgentState):
        return "final_answer"  # For now, always go to final answer
    
    workflow.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {"final_answer": "final_answer"}
    )
    
    workflow.add_edge("final_answer", END)
    
    return workflow.compile()


graph = build_graph()
