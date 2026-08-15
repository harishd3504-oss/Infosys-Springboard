from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, VoiceRecording, ProgressReport
from app.schemas.schemas import VoiceSubmit, VoiceRecordingOut
from app.middleware.auth_middleware import get_current_user
from app.services.speech_service import speech_service

router = APIRouter(prefix="/voice", tags=["Voice Processing"])

@router.post("", response_model=VoiceRecordingOut)
def evaluate_voice_recording(
    data: VoiceSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not data.target_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target sentence or word to read is required for voice practice."
        )

    # Validate audio payload size (max 8MB)
    if data.audio_base64 and len(data.audio_base64) > 8 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Audio payload exceeds maximum allowed size (8MB)."
        )

    # Process voice via SpeechService (Sarvam AI / Accurate Matching)
    eval_res = speech_service.process_voice_recording(
        target_text=data.target_text,
        audio_base64=data.audio_base64,
        transcription=data.transcription,
        language=current_user.learning_language or "English"
    )

    # Create VoiceRecording entity
    recording = VoiceRecording(
        user_id=current_user.id,
        lesson_id=data.lesson_id,
        target_text=data.target_text,
        transcribed_text=eval_res.get("transcribed_text"),
        pronunciation_score=eval_res.get("pronunciation_score", 85.0),
        accuracy_score=eval_res.get("accuracy_score", 85.0),
        fluency_score=eval_res.get("fluency_score", 85.0),
        overall_score=eval_res.get("overall_score", 85.0),
        feedback=eval_res.get("feedback")
    )
    db.add(recording)

    # Reward XP for voice practice
    current_user.xp += 15

    # Update ProgressReport speaking proficiency
    progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
    if progress:
        recordings = db.query(VoiceRecording).filter(VoiceRecording.user_id == current_user.id).all()
        all_scores = [r.overall_score for r in recordings] + [recording.overall_score]
        avg_speaking = sum(all_scores) / len(all_scores)
        progress.avg_speaking_score = round(avg_speaking, 1)
        progress.speaking_proficiency = round(avg_speaking, 1)

    db.commit()
    db.refresh(recording)

    return recording
