"""Data Retrieval Agent - Improved robustness."""

from typing import Dict, Any
from langchain_core.messages import HumanMessage
from analytixai.agents.state import AgentState
from analytixai.agents.schemas import PandasCodeOutput
from analytixai.services.data_ingestion.service import data_ingestion_service
from analytixai.services.llm_service import llm_service
from analytixai.core.logging import logger
import pandas as pd


async def data_retrieval_node(state: AgentState) -> AgentState:
    """Execute data retrieval with robust result handling."""
    
    data_id = state.get("data_id")
    if not data_id:
        state["final_response"] = {"message": "No data loaded. Please upload a dataset first."}
        return state

    user_query = state["messages"][-1]["content"]
    store_key = f"{state['user_id']}:{data_id}"
    data_entry = data_ingestion_service.data_store.get(store_key)

    if not data_entry:
        state["final_response"] = {"message": "Data not found."}
        return state

    df = data_entry["dataframe"]

    system_prompt = """
    You are a pandas expert. Generate **only** valid pandas code.
    Use the variable 'df'. Return clean executable code. No extra text.
    """

    try:
        structured_llm = llm_service.llm.with_structured_output(PandasCodeOutput)
        
        result: PandasCodeOutput = await structured_llm.ainvoke([
            HumanMessage(content=system_prompt),
            HumanMessage(content=f"Query: {user_query}\nColumns: {list(df.columns)}")
        ])

        code = result.code.strip()
        logger.info("Executing pandas code", extra={"code": code, "user_id": state["user_id"]})

        # Safe execution
        local_vars = {"df": df, "pd": pd}
        execution_result = eval(code, {"__builtins__": {}, "pd": pd}, local_vars)

        # Robust result conversion
        if isinstance(execution_result, pd.DataFrame):
            result_str = execution_result.head(10).to_dict('records')
        elif isinstance(execution_result, pd.Series):
            result_str = execution_result.head(20).to_dict()
        else:
            result_str = str(execution_result)[:1000]

        state["final_response"] = {
            "message": f"✅ Query executed successfully.\n\n**Code:**\n{code}\n\n**Result:**\n{result_str}",
            "code": code,
            "result": result_str
        }

        logger.info("Data retrieval successful", extra={"user_id": state["user_id"], "data_id": data_id})

    except Exception as e:
        logger.error("Data retrieval failed", exc_info=True)
        state["final_response"] = {
            "message": f"❌ Error executing query: {str(e)}",
            "error": str(e)
        }

    return state
