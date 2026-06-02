"""LLM Service using LangChain + ChatOpenAI."""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Optional, List, Dict, Any
from analytixai.core.config import settings
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser


class LLMService:
    """Centralized LLM service for the entire application."""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL,
            temperature=settings.OPENAI_TEMPERATURE,
            max_tokens=2048,
            streaming=False,  # We can enable later for real-time
        )
        logger.info("LLMService initialized", extra={
            "model": settings.OPENAI_MODEL,
            "environment": settings.ENVIRONMENT
        })

    async def chat_completion(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        current_user: Optional[CurrentUser] = None,
        temperature: Optional[float] = None
    ) -> str:
        """Generate chat completion with proper context."""
        
        messages = []
        
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        
        messages.append(HumanMessage(content=user_message))

        try:
            logger.info("LLM request started", extra={
                "model": settings.OPENAI_MODEL,
                "user_id": current_user.user_id if current_user else None,
                "message_length": len(user_message)
            })

            response = await self.llm.ainvoke(messages)
            
            logger.info("LLM request completed", extra={
                "user_id": current_user.user_id if current_user else None
            })
            
            return response.content

        except Exception as e:
            logger.error("LLM request failed", exc_info=True, extra={
                "user_id": current_user.user_id if current_user else None
            })
            raise

    def get_llm(self):
        """Return raw LLM instance for LangGraph agents."""
        return self.llm


# Global instance
llm_service = LLMService()
