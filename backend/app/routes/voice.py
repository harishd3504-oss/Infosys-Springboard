from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, VoiceRecording, ProgressReport
from app.schemas.schemas import VoiceSubmit, VoiceRecordingOut
from app.middleware.auth_middleware import get_current_user
from app.services.voice.voice_analysis_service import voice_analysis_service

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

    # Process voice via VoiceAnalysisService (VAD + Anti-Spoof Authenticity + Alignment)
    eval_res = voice_analysis_service.analyze_voice_recording(
        target_text=data.target_text,
        audio_base64=data.audio_base64,
        transcription=data.transcription,
        attempt_id=data.attempt_id,
        duration_seconds=data.duration_seconds,
        language=data.language or current_user.learning_language or "English"
    )

    analysis_data = eval_res.get("analysis", {})
    speech_score = analysis_data.get("speech_score", {})
    content_acc = analysis_data.get("content_accuracy", {})
    transcription_data = analysis_data.get("transcription", {})

    pronunciation_score = speech_score.get("pronunciation_accuracy", 0.0)
    accuracy_score = content_acc.get("score", 0.0)
    fluency_score = speech_score.get("fluency", 0.0)
    overall_score = analysis_data.get("final_score", 0.0)

    # Create VoiceRecording entity
    recording = VoiceRecording(
        user_id=current_user.id,
        lesson_id=data.lesson_id,
        target_text=data.target_text,
        transcribed_text=transcription_data.get("text", ""),
        pronunciation_score=pronunciation_score,
        accuracy_score=accuracy_score,
        fluency_score=fluency_score,
        overall_score=overall_score,
        feedback=eval_res.get("message")
    )
    db.add(recording)

    # Reward XP for genuine valid voice practice
    if eval_res.get("status") == "success":
        current_user.xp += 15

    # Update ProgressReport speaking proficiency if valid speech
    if eval_res.get("status") == "success":
        progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
        if progress:
            recordings = db.query(VoiceRecording).filter(VoiceRecording.user_id == current_user.id).all()
            all_scores = [r.overall_score for r in recordings if r.overall_score > 0] + [overall_score]
            if all_scores:
                avg_speaking = sum(all_scores) / len(all_scores)
                progress.avg_speaking_score = round(avg_speaking, 1)
                progress.speaking_proficiency = round(avg_speaking, 1)

    db.commit()
    db.refresh(recording)

    # Attach detailed response fields to response object
    recording.status = eval_res.get("status", "success")
    recording.reason = eval_res.get("reason", "HUMAN_SPEECH_VALIDATED")
    recording.attempt_id = eval_res.get("attempt_id")
    recording.analysis = analysis_data

    return recording


LANGUAGE_TTS_CODE = {
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Telugu": "te",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Bengali": "bn",
    "Punjabi": "pa"
}

@router.get("/tts")
async def generate_target_tts(
    text: str,
    language: str = "English"
):
    """Generates authentic MP3 audio for target practice sentence for offline playback and download."""
    import urllib.parse
    import httpx
    from fastapi.responses import Response

    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Text is required for TTS generation."
        )

    lang_code = LANGUAGE_TTS_CODE.get(language, "en")
    encoded_text = urllib.parse.quote(text[:300].strip())
    tts_url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={encoded_text}&tl={lang_code}&client=tw-ob"

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(tts_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            if resp.status_code == 200 and resp.content:
                safe_lang = language.lower()
                return Response(
                    content=resp.content,
                    media_type="audio/mpeg",
                    headers={
                        "Content-Disposition": f'attachment; filename="sahaayak-voice-practice-{safe_lang}.mp3"',
                        "Cache-Control": "public, max-age=86400"
                    }
                )
    except Exception as err:
        pass

    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="TTS audio generation is temporarily unavailable."
    )


