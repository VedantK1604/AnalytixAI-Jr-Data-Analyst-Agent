"""Conversation memory management."""

from typing import Dict, List, Optional
from datetime import datetime
from analytixai.schemas.chat import ChatMessage
from analytixai.core.logging import logger

class ConversationMemoryService:
    """In-memory conversation store (replace with Redis later)."""
    
    def __init__(self):
        self.conversations: Dict[str, List[ChatMessage]] = {}
        logger.info("ConversationMemoryService initialized")

    def get_conversation(self, conversation_id: str) -> List[ChatMessage]:
        """Get conversation history."""
        return self.conversations.get(conversation_id, [])

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        """Add message to conversation."""
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = []
        
        message = ChatMessage(role=role, content=content)
        self.conversations[conversation_id].append(message)
        
        # Keep only last 20 messages (prevent memory bloat)
        if len(self.conversations[conversation_id]) > 20:
            self.conversations[conversation_id] = self.conversations[conversation_id][-20:]

    def get_history_for_llm(self, conversation_id: str) -> List[Dict]:
        """Format history for LLM input."""
        messages = self.get_conversation(conversation_id)
        return [{"role": m.role, "content": m.content} for m in messages]


# Global instance
memory_service = ConversationMemoryService()
