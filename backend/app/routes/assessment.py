from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from app.database import get_db
from app.models.models import User, Assessment, LearningPath, ProgressReport
from app.schemas.schemas import AssessmentSubmit, AssessmentOut
from app.middleware.auth_middleware import get_current_user
from app.services.recommendation_service import recommendation_service
from app.routes.notifications import create_notification

router = APIRouter(prefix="/assessment", tags=["Assessment"])

# Expected correct answers for standardized evaluation across 3 distinct difficulty levels
LEVEL_EVAL_KEYS = {
    "Beginner": {
        "reading": {
            "q1": ["To read and walk", "To read and walk to workshop", "To read", "To learn"],
            "q2": ["6:00 AM", "6:00 am", "6 am"],
            "q3": ["Warm water", "warm water", "Water", "water"],
            "q4": ["News passage", "news passage", "Newspaper", "news"],
            "q5": ["Community workshop", "community workshop", "Workshop", "workshop"]
        },
        "vocabulary": {
            "v1": ["Book", "book", "கிதாப்", "పుస్తకం", "किताब", "ಪುಸ್ತಕ", "പുസ്തകം", "पुस्तक", "પુસ્તક", "বই", "ਕਿਤਾਬ"],
            "v2": ["Breakfast", "breakfast", "காலை உணவு", "అల్పాహారం", "नाश्ता", "ತಿಂಡಿ", "പ്രഭാതഭക്ഷണം", "नाश्ता", "નાસ્તો", "প্রাতঃরাশ", "ਨਾਸ਼ਤਾ"],
            "v3": ["Joyful", "joyful", "மகிழ்ச்சியானவர்", "ఆనందంగా", "आनंदित", "ಸಂತೋಷ", "സന്തോഷം", "आनंदी", "આનંદી", "আনন্দিত", "ਖੁਸ਼"],
            "v4": ["Cold", "cold", "குளிர்", "చల్లని", "ठंडा", "ತಂಪು", "തണുപ്പ്", "थंड", "ઠંડુ", "ঠান্ডা", "ਠੰਢਾ"],
            "v5": ["School", "school", "பள்ளி", "పాఠశాల", "स्कूल", "ಶಾಲೆ", "സ്കൂൾ", "शाळा", "શાળા", "বিদ্যালয়", "ਸਕੂਲ"]
        },
        "listening": {
            "l1": ["Welcome to Sahaayak", "welcome to sahaayak", "Welcome to Sahaayak AI Literacy Platform."],
            "l2": ["Good morning, let us start our lesson.", "Good morning"],
            "l3": ["Books open doors to new worlds.", "Books open doors"],
            "l4": ["Knowledge is power.", "knowledge is power"],
            "l5": ["Learning everyday makes you confident.", "Learning everyday"]
        }
    },
    "Intermediate": {
        "reading": {
            "q1": ["Solar power and smart sensors", "Solar power", "Renewable energy"],
            "q2": ["Reduces energy costs significantly", "Reduces costs", "Save energy"],
            "q3": ["High initial installation costs", "Installation costs", "High investment"],
            "q4": ["Data analytics and real-time monitoring", "Analytics", "Monitoring"],
            "q5": ["Encourage sustainable community practices", "Sustainability", "Community growth"]
        },
        "vocabulary": {
            "v1": ["Collaborate", "collaborate", "सहकार्य", "സഹകരിക്കുക", "ಸಹಯೋಗ", "સહકાર", "সহযোগিতা"],
            "v2": ["Resilient", "resilient", "दृढ़", "స్థితિસ્થાపక", "ಮನೋಧೈರ್ಯ", "ਸਹਿਣਸ਼ੀਲ"],
            "v3": ["Ambiguous", "ambiguous", "अस्पष्ट", "అస్పష్టమైన", "ಅಸ್ಪಷ್ಟ", "অস্পষ্ট"],
            "v4": ["Perseverance", "perseverance", "दृढ़ता", "పట్టుదల", "ಸತತ ಪ್ರಯತ್ನ", "ਅਧਿਐਨ"],
            "v5": ["Comprehensive", "comprehensive", "व्यापक", "సమగ్రమైన", "ವ್ಯಾಪಕ", "ਸਮੁੱਚਾ"]
        },
        "listening": {
            "l1": ["Technology and literacy together transform modern communities."],
            "l2": ["Consistent daily practice develops strong analytical thinking."],
            "l3": ["Understanding complex ideas requires focused reading habits."],
            "l4": ["Effective communication bridges cultural perspectives seamlessly."],
            "l5": ["Lifelong learning empowers individuals to adapt to change."]
        }
    },
    "Advanced": {
        "reading": {
            "q1": ["Subtle socioeconomic disparities and educational inequities", "Inequities", "Disparities"],
            "q2": ["Fostering critical epistemological inquiry", "Critical thinking", "Epistemological inquiry"],
            "q3": ["Algorithmic bias and digital infrastructure deficits", "Digital divide", "Infrastructure deficit"],
            "q4": ["Integrating multidisciplinary pedagogical paradigms", "Multidisciplinary learning"],
            "q5": ["Cultivating autonomous, lifelong self-directed scholarship", "Self-directed scholarship"]
        },
        "vocabulary": {
            "v1": ["Eloquent", "eloquent", "वाक्पटु", "సుభాషిత", "ಪ್ರಭಾವಶಾಲಿ ಭಾಷಣ", "বাগ্মী"],
            "v2": ["Ephemeral", "ephemeral", "अल्पकालिक", "క్షణికమైన", "ಕ್ಷಣಿಕ", "ক্ষণস্থায়ী"],
            "v3": ["Pragmatic", "pragmatic", "व्यावहारिक", "ఆచರಣಾత్మక", "ಪ್ರಾಯೋಗಿಕ", "বাস্তববাদী"],
            "v4": ["Equivocal", "equivocal", "द्व্যರ್ಥਕ", "సందిగ్ధ", "ద్వంద్వార్థక", "ਸੰਦਿਗਧ"],
            "v5": ["Ubiquitous", "ubiquitous", "सर्वव्यापी", "సర్వవ్యాప్త", "ಸರ್ವವ್ಯಾಪಿ", "সর্বব্যাপী"]
        },
        "listening": {
            "l1": ["Philosophical inquiry deepens our cognitive synthesis of complex literature."],
            "l2": ["Critical discernment distinguishes nuanced rhetoric from empirical fact."],
            "l3": ["Mastery of articulate linguistic expression unlocks transformative leadership."],
            "l4": ["Synthesizing multidisciplinary perspectives enriches intellectual discourse."],
            "l5": ["Autonomous intellectual rigor is the foundation of scholarly innovation."]
        }
    }
}


@router.post("", response_model=AssessmentOut)
def submit_assessment(
    data: AssessmentSubmit, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    selected_level = (data.level or data.selected_level or "Beginner").strip()
    if selected_level not in ["Beginner", "Intermediate", "Advanced"]:
        selected_level = "Beginner"

    eval_keys = LEVEL_EVAL_KEYS.get(selected_level, LEVEL_EVAL_KEYS["Beginner"])
    reading_key = eval_keys["reading"]
    vocab_key = eval_keys["vocabulary"]
    listening_key = eval_keys["listening"]

    # 1. Reading Score (5 questions, 20 pts each)
    r_correct = 0
    for q_id, valid_opts in reading_key.items():
        user_ans = str(data.reading_answers.get(q_id, "")).strip()
        if any(user_ans.lower() in opt.lower() or opt.lower() in user_ans.lower() for opt in valid_opts):
            r_correct += 1
        elif user_ans:  # partial credit for attempt
            r_correct += 0.5
    raw_reading = round((r_correct / 5.0) * 100.0, 1)

    # 2. Writing Score (5 prompts, 20 pts each)
    w_points = 0.0
    writing_dict = data.writing_response if isinstance(data.writing_response, dict) else {"w1": str(data.writing_response)}
    for i in range(1, 6):
        w_text = str(writing_dict.get(f"w{i}", "")).strip()
        if not w_text:
            continue
        words = len(w_text.split())
        if words >= 4:
            w_points += 20.0
        elif words >= 2:
            w_points += 15.0
        elif words >= 1:
            w_points += 10.0
    raw_writing = round(min(100.0, max(20.0 if any(writing_dict.values()) else 0.0, w_points)), 1)

    # 3. Vocabulary Score (5 questions, 20 pts each)
    v_correct = 0
    for v_id, valid_opts in vocab_key.items():
        user_ans = str(data.vocabulary_answers.get(v_id, "")).strip()
        if any(user_ans.lower() in opt.lower() or opt.lower() in user_ans.lower() for opt in valid_opts):
            v_correct += 1
        elif user_ans:
            v_correct += 0.5
    raw_vocab = round((v_correct / 5.0) * 100.0, 1)

    # 4. Listening Score (5 questions, 20 pts each)
    l_correct = 0
    for l_id, valid_opts in listening_key.items():
        user_ans = str(data.listening_answers.get(l_id, "")).strip()
        if any(user_ans.lower() in opt.lower() or opt.lower() in user_ans.lower() for opt in valid_opts):
            l_correct += 1
        elif user_ans:
            l_correct += 0.5
    raw_listening = round((l_correct / 5.0) * 100.0, 1)

    # 5. Speaking Score
    spk_transcript = (data.speaking_transcript or "").strip()
    if spk_transcript:
        spk_words = len(spk_transcript.split())
        raw_speaking = round(min(100.0, max(40.0, spk_words * 18.0)), 1)
    else:
        raw_speaking = 60.0

    # 6. Pronunciation Score
    if data.pronunciation_score_input is not None and data.pronunciation_score_input > 0:
        pronunciation_score = float(data.pronunciation_score_input)
    else:
        pronunciation_score = raw_speaking

    # Calculate calibrated level-based score
    # Beginner: (0-40), Intermediate: (41-75), Advanced: (76-100)
    raw_avg = (raw_reading + raw_writing + raw_vocab + raw_listening + raw_speaking + pronunciation_score) / 6.0
    
    if selected_level == "Beginner":
        # Scale into 20 - 40 range based on performance
        total_score = round(20.0 + (raw_avg / 100.0) * 20.0, 1)
        reading_score = round(20.0 + (raw_reading / 100.0) * 20.0, 1)
        writing_score = round(20.0 + (raw_writing / 100.0) * 20.0, 1)
        vocabulary_score = round(20.0 + (raw_vocab / 100.0) * 20.0, 1)
        listening_score = round(20.0 + (raw_listening / 100.0) * 20.0, 1)
        speaking_score = round(20.0 + (raw_speaking / 100.0) * 20.0, 1)
        assigned_level = "Beginner"
    elif selected_level == "Intermediate":
        # Scale into 45 - 75 range based on performance
        total_score = round(45.0 + (raw_avg / 100.0) * 30.0, 1)
        reading_score = round(45.0 + (raw_reading / 100.0) * 30.0, 1)
        writing_score = round(45.0 + (raw_writing / 100.0) * 30.0, 1)
        vocabulary_score = round(45.0 + (raw_vocab / 100.0) * 30.0, 1)
        listening_score = round(45.0 + (raw_listening / 100.0) * 30.0, 1)
        speaking_score = round(45.0 + (raw_speaking / 100.0) * 30.0, 1)
        assigned_level = "Intermediate"
    else:  # Advanced
        # Scale into 76 - 98 range based on performance
        total_score = round(76.0 + (raw_avg / 100.0) * 22.0, 1)
        reading_score = round(76.0 + (raw_reading / 100.0) * 22.0, 1)
        writing_score = round(76.0 + (raw_writing / 100.0) * 22.0, 1)
        vocabulary_score = round(76.0 + (raw_vocab / 100.0) * 22.0, 1)
        listening_score = round(76.0 + (raw_listening / 100.0) * 22.0, 1)
        speaking_score = round(76.0 + (raw_speaking / 100.0) * 22.0, 1)
        assigned_level = "Advanced"

    # Save Assessment record
    assessment = Assessment(
        user_id=current_user.id,
        target_language=data.target_language,
        reading_score=reading_score,
        writing_score=writing_score,
        vocabulary_score=vocabulary_score,
        listening_score=listening_score,
        speaking_score=speaking_score,
        pronunciation_score=pronunciation_score,
        total_score=total_score,
        assigned_level=assigned_level,
        details={
            "selected_level": selected_level,
            "writing_sample": writing_dict,
            "reading_answers": data.reading_answers,
            "vocab_answers": data.vocabulary_answers,
            "listening_answers": data.listening_answers,
            "speaking_transcript": spk_transcript
        }
    )
    db.add(assessment)

    # Update user level & mark onboarded
    current_user.current_level = assigned_level
    current_user.learning_language = data.target_language
    current_user.is_onboarded = True
    current_user.xp += 50  # Reward 50 XP for finishing diagnostic assessment

    # Update progress report
    progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
    if progress:
        progress.reading_proficiency = reading_score
        progress.writing_proficiency = writing_score
        progress.listening_proficiency = listening_score
        progress.speaking_proficiency = speaking_score
        progress.xp_earned += 50

    # Generate Learning Path
    rec = recommendation_service.generate_recommendations(assigned_level, data.target_language)
    learning_path = db.query(LearningPath).filter(LearningPath.user_id == current_user.id).first()
    if not learning_path:
        learning_path = LearningPath(
            user_id=current_user.id,
            target_language=data.target_language,
            assigned_level=assigned_level,
            modules=rec["path_structure"]
        )
        db.add(learning_path)
    else:
        learning_path.assigned_level = assigned_level
        learning_path.target_language = data.target_language
        learning_path.modules = rec["path_structure"]

    # Send placement notification
    create_notification(
        db,
        user_id=current_user.id,
        type="assessment",
        title=f"Assessment Complete: {assigned_level} Level!",
        message=f"You scored {total_score}% in {selected_level} diagnostic assessment (+50 XP). Your personalized learning path is activated!",
        icon="🎯"
    )

    db.commit()
    db.refresh(assessment)

    return assessment


@router.get("/questions")
def get_assessment_questions(
    level: str = Query("Beginner", pattern="^(Beginner|Intermediate|Advanced)$"),
    language: str = Query("English")
):
    """Returns dynamic level-specific questions for frontend diagnostic."""
    return {"level": level, "language": language}


@router.get("", response_model=AssessmentOut)
def get_latest_assessment(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    assessment = db.query(Assessment).filter(Assessment.user_id == current_user.id).order_by(Assessment.created_at.desc()).first()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No initial assessment found for user"
        )
    return assessment
