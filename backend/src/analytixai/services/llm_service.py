"""LLM Service using LangChain + ChatOpenAI."""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Optional, List, Dict, Any
from analytixai.core.config import settings
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser


class LLMService:
    """Centralized LLM service."""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL,
            temperature=settings.OPENAI_TEMPERATURE,
            max_tokens=2048,
        )
        logger.info("LLMService initialized", extra={"model": settings.OPENAI_MODEL})

    async def chat_completion(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        history: Optional[List[Dict]] = None,
        current_user: Optional[CurrentUser] = None
    ) -> str:
        """Generate chat completion with full conversation history."""
        
        messages = []
        
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        
        # Add history if available
        if history:
            for msg in history:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(SystemMessage(content=msg["content"]))  # or AIMessage

        # Add current user message
        messages.append(HumanMessage(content=user_message))

        try:
            logger.info("LLM request started", extra={
                "model": settings.OPENAI_MODEL,
                "user_id": current_user.user_id if current_user else None,
                "history_length": len(history) if history else 0
            })

            response = await self.llm.ainvoke(messages)
            return response.content

        except Exception as e:
            logger.error("LLM request failed", exc_info=True)
            raise


# Global instance
llm_service = LLMService()
