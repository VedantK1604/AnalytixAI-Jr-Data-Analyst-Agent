"""Service to handle chat with data context."""

from typing import Optional
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser
from analytixai.services.data_ingestion.service import data_ingestion_service
from analytixai.services.llm_service import llm_service


class DataChatService:
    """Handles chat when data is attached."""

    async def generate_response(
        self,
        message: str,
        conversation_id: str,
        data_id: Optional[str],
        current_user: CurrentUser
    ) -> str:
        """Generate LLM response with data context if available."""
        
        context = ""
        
        if data_id:
            store_key = f"{current_user.user_id}:{data_id}"
            data_entry = data_ingestion_service.data_store.get(store_key)
            
            if data_entry:
                profile = data_entry["profile"]
                df = data_entry["dataframe"]
                
                context = f"""
                You have access to a dataset with the following properties:
                - Filename: {profile.filename}
                - Rows: {profile.num_rows}, Columns: {profile.num_columns}
                - Columns: {', '.join(profile.columns[:10])}
                
                Sample data:
                {str(profile.sample_data[:3])}
                
                Use this data to answer the user's question accurately.
                """
                logger.info("Data context attached to chat", extra={
                    "user_id": current_user.user_id,
                    "data_id": data_id,
                    "rows": profile.num_rows
                })
            else:
                context = "Note: The requested data_id was not found."

        system_prompt = f"""
        You are AnalytixAI, an expert junior data analyst.
        {context}
        Be helpful, concise, and accurate. If asked about data, use the provided context.
        """

        response = await llm_service.chat_completion(
            user_message=message,
            system_prompt=system_prompt,
            current_user=current_user
        )
        
        return response


# Global instance
data_chat_service = DataChatService()
