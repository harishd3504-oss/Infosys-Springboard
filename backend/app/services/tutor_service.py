import logging
from typing import Dict, Any, List
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)

class TutorService:
    def answer_query(
        self, 
        query: str, 
        language: str = "English", 
        native_language: str = "Hindi",
        lesson_context: str = ""
    ) -> Dict[str, Any]:
        """AI Tutor question answering powered by unified AIService."""
        return ai_service.chat(
            message=query,
            conversation_history=[],
            language=language,
            native_language=native_language,
            lesson_context=lesson_context
        )

tutor_service = TutorService()
