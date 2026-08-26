from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from app.database import get_db
from app.models.models import User, AIConversation, AIMessage, Lesson
from app.schemas.schemas import TutorQuery, TutorResponse, AIChatRequest, AIChatResponse, AIConversationOut, AIMessageOut
from app.middleware.auth_middleware import get_current_user
from app.services.ai_service import ai_service

import re

PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"disregard\s+(all\s+)?(previous|prior)\s+rules",
    r"system\s*prompt",
    r"you\s+are\s+now\s+dan",
    r"reveal\s+(your\s+)?instructions",
    r"jailbreak",
    r"bypass\s+safety"
]

def check_prompt_injection(text: str) -> bool:
    lowered = text.lower()
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            return True
    return False

router = APIRouter(prefix="/tutor", tags=["AI Tutor"])


@router.post("", response_model=TutorResponse)
@router.post("/ask", response_model=TutorResponse)
def ask_ai_tutor(
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Accepts both {message, lesson_id} and {query, lesson_id} formats.
    Performs RAG context retrieval and returns smart tutoring response.
    """
    message_text = (payload.get("message") or payload.get("query") or "").strip()
    lesson_id = payload.get("lesson_id") or payload.get("context_lesson_id")
    
    if not message_text:
        raise HTTPException(status_code=400, detail="Query message cannot be empty")

    if len(message_text) > 3000:
        raise HTTPException(status_code=400, detail="Message is too long (max 3000 characters)")

    # Prompt injection guardrail
    if check_prompt_injection(message_text):
        return {
            "answer": "I am Sahaayak AI, your dedicated literacy assistant. I am here to help you learn and practice reading, writing, and speaking! Please ask any question about literacy, vocabulary, or lesson concepts.",
            "suggestions": ["Show today's vocabulary", "Practice reading", "Start lesson 1"],
            "source": "Sahaayak AI (Safety Guardrail)"
        }

    # Fetch lesson context if lesson_id provided
    lesson_context = ""
    if lesson_id:
        lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
        if lesson:
            lesson_context = f"Lesson: {lesson.title}. Material: {lesson.reading_material or ''}"

    # Initialize AI knowledge base if needed
    ai_service.initialize_knowledge_base(db)

    target_lang = payload.get("language") or current_user.learning_language or "English"
    native_lang = payload.get("native_language") or current_user.native_language or "Hindi"

    # Get answer
    res = ai_service.chat(
        message=message_text,
        conversation_history=[],
        language=target_lang,
        native_language=native_lang,
        lesson_context=lesson_context
    )
    if isinstance(res, dict) and "source" not in res:
        res["source"] = f"Sahaayak AI ({target_lang} Literacy Assistant)"
    elif isinstance(res, dict) and target_lang not in res.get("source", ""):
        res["source"] = f"{res.get('source', 'Sahaayak AI')} ({target_lang})"
    return res

@router.post("/chat", response_model=AIChatResponse)
def chat_with_tutor(
    req: AIChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Full conversational endpoint saving messages into database."""
    cleaned_message = req.message.strip()
    if not cleaned_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    if len(cleaned_message) > 3000:
        raise HTTPException(status_code=400, detail="Message is too long (max 3000 characters)")

    conversation = None

    if req.conversation_id:
        conversation = db.query(AIConversation).filter(
            AIConversation.id == req.conversation_id,
            AIConversation.user_id == current_user.id
        ).first()
    
    if not conversation:
        title = req.message[:40] + ("..." if len(req.message) > 40 else "")
        conversation = AIConversation(
            user_id=current_user.id,
            title=title
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # Save user message
    user_msg = AIMessage(
        conversation_id=conversation.id,
        role="user",
        content=req.message
    )
    db.add(user_msg)
    db.commit()

    # Load history for context
    history_records = db.query(AIMessage).filter(
        AIMessage.conversation_id == conversation.id
    ).order_by(AIMessage.created_at.asc()).all()

    conversation_history = [
        {"role": m.role, "content": m.content}
        for m in history_records
    ]

    lesson_context = ""
    if req.lesson_id:
        lesson = db.query(Lesson).filter(Lesson.id == req.lesson_id).first()
        if lesson:
            lesson_context = f"Lesson: {lesson.title}. Material: {lesson.reading_material or ''}"

    ai_service.initialize_knowledge_base(db)

    res = ai_service.chat(
        message=req.message,
        conversation_history=conversation_history,
        language=current_user.learning_language or "English",
        native_language=current_user.native_language or "Hindi",
        lesson_context=lesson_context
    )

    # Save bot message
    bot_msg = AIMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=res["answer"],
        source=res.get("source", "AI Tutor"),
        suggestions=res.get("suggestions", [])
    )
    db.add(bot_msg)
    db.commit()

    return {
        "answer": res["answer"],
        "conversation_id": conversation.id,
        "suggestions": res.get("suggestions", []),
        "source": res.get("source", "AI Tutor")
    }

@router.get("/conversations", response_model=List[AIConversationOut])
def get_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    convs = db.query(AIConversation).filter(
        AIConversation.user_id == current_user.id
    ).order_by(AIConversation.updated_at.desc()).limit(20).all()

    result = []
    for c in convs:
        count = db.query(AIMessage).filter(AIMessage.conversation_id == c.id).count()
        result.append({
            "id": c.id,
            "title": c.title,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
            "message_count": count
        })
    return result

@router.get("/conversations/{conversation_id}/messages", response_model=List[AIMessageOut])
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conv = db.query(AIConversation).filter(
        AIConversation.id == conversation_id,
        AIConversation.user_id == current_user.id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = db.query(AIMessage).filter(
        AIMessage.conversation_id == conversation_id
    ).order_by(AIMessage.created_at.asc()).all()

    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "source": m.source,
            "suggestions": m.suggestions or [],
            "created_at": m.created_at
        }
        for m in messages
    ]
