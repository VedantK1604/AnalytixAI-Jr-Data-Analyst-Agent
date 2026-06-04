"""Service to handle chat with data context."""

from typing import Optional, Dict, Any
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser
from analytixai.services.data_ingestion.service import data_ingestion_service
from analytixai.services.llm_service import llm_service
from analytixai.services.visualization_service import visualization_service


class DataChatService:
    """Handles chat when data is attached with visualization support."""

    async def generate_response(
        self,
        message: str,
        conversation_id: str,
        data_id: Optional[str],
        current_user: CurrentUser
    ) -> Dict[str, Any]:
        """Generate LLM response + visualizations if data is present."""
        
        context = ""
        visualizations = []
        
        if data_id:
            store_key = f"{current_user.user_id}:{data_id}"
            data_entry = data_ingestion_service.data_store.get(store_key)
            
            if data_entry:
                profile = data_entry["profile"]
                context = f"""
                Dataset: {profile.filename}
                Rows: {profile.num_rows}, Columns: {profile.num_columns}
                Columns: {', '.join(profile.columns[:15])}
                Sample: {str(profile.sample_data[:2])}
                """
                visualizations = await visualization_service.generate_visualizations(
                    data_id, message, current_user
                )

        system_prompt = f"""
        You are AnalytixAI, a professional junior data analyst.
        {context}
        Analyze the data and answer accurately. Suggest insights.
        """

        response_text = await llm_service.chat_completion(
            user_message=message,
            system_prompt=system_prompt,
            current_user=current_user
        )
        
        return {
            "text": response_text,
            "visualizations": visualizations
        }


# Global instance
data_chat_service = DataChatService()
