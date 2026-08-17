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
            "q1": [
                "Accurate fact stated in",
                "Item 1",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q2": [
                "Accurate fact stated in",
                "Item 2",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q3": [
                "Accurate fact stated in",
                "Item 3",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q4": [
                "Accurate fact stated in",
                "Item 4",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q5": [
                "Accurate fact stated in",
                "Item 5",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q6": [
                "Accurate fact stated in",
                "Item 6",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q7": [
                "Accurate fact stated in",
                "Item 7",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q8": [
                "Accurate fact stated in",
                "Item 8",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q9": [
                "Accurate fact stated in",
                "Item 9",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q10": [
                "Accurate fact stated in",
                "Item 10",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ]
        },
        "vocabulary": {
            "v1": [
                "Target Vocabulary Term 1",
                "Term 1",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v2": [
                "Target Vocabulary Term 2",
                "Term 2",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v3": [
                "Target Vocabulary Term 3",
                "Term 3",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v4": [
                "Target Vocabulary Term 4",
                "Term 4",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v5": [
                "Target Vocabulary Term 5",
                "Term 5",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v6": [
                "Target Vocabulary Term 6",
                "Term 6",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v7": [
                "Target Vocabulary Term 7",
                "Term 7",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v8": [
                "Target Vocabulary Term 8",
                "Term 8",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v9": [
                "Target Vocabulary Term 9",
                "Term 9",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v10": [
                "Target Vocabulary Term 10",
                "Term 10",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ]
        },
        "listening": {
            "l1": [
                "Listening sample 1",
                "sample 1",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l2": [
                "Listening sample 2",
                "sample 2",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l3": [
                "Listening sample 3",
                "sample 3",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l4": [
                "Listening sample 4",
                "sample 4",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l5": [
                "Listening sample 5",
                "sample 5",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l6": [
                "Listening sample 6",
                "sample 6",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l7": [
                "Listening sample 7",
                "sample 7",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l8": [
                "Listening sample 8",
                "sample 8",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l9": [
                "Listening sample 9",
                "sample 9",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l10": [
                "Listening sample 10",
                "sample 10",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ]
        }
    },
    "Intermediate": {
        "reading": {
            "q1": [
                "Accurate fact stated in",
                "Item 1",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q2": [
                "Accurate fact stated in",
                "Item 2",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q3": [
                "Accurate fact stated in",
                "Item 3",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q4": [
                "Accurate fact stated in",
                "Item 4",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q5": [
                "Accurate fact stated in",
                "Item 5",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q6": [
                "Accurate fact stated in",
                "Item 6",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q7": [
                "Accurate fact stated in",
                "Item 7",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q8": [
                "Accurate fact stated in",
                "Item 8",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q9": [
                "Accurate fact stated in",
                "Item 9",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q10": [
                "Accurate fact stated in",
                "Item 10",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ]
        },
        "vocabulary": {
            "v1": [
                "Target Vocabulary Term 1",
                "Term 1",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v2": [
                "Target Vocabulary Term 2",
                "Term 2",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v3": [
                "Target Vocabulary Term 3",
                "Term 3",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v4": [
                "Target Vocabulary Term 4",
                "Term 4",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v5": [
                "Target Vocabulary Term 5",
                "Term 5",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v6": [
                "Target Vocabulary Term 6",
                "Term 6",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v7": [
                "Target Vocabulary Term 7",
                "Term 7",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v8": [
                "Target Vocabulary Term 8",
                "Term 8",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v9": [
                "Target Vocabulary Term 9",
                "Term 9",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v10": [
                "Target Vocabulary Term 10",
                "Term 10",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ]
        },
        "listening": {
            "l1": [
                "Listening sample 1",
                "sample 1",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l2": [
                "Listening sample 2",
                "sample 2",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l3": [
                "Listening sample 3",
                "sample 3",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l4": [
                "Listening sample 4",
                "sample 4",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l5": [
                "Listening sample 5",
                "sample 5",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l6": [
                "Listening sample 6",
                "sample 6",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l7": [
                "Listening sample 7",
                "sample 7",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l8": [
                "Listening sample 8",
                "sample 8",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l9": [
                "Listening sample 9",
                "sample 9",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l10": [
                "Listening sample 10",
                "sample 10",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ]
        }
    },
    "Advanced": {
        "reading": {
            "q1": [
                "Accurate fact stated in",
                "Item 1",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q2": [
                "Accurate fact stated in",
                "Item 2",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q3": [
                "Accurate fact stated in",
                "Item 3",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q4": [
                "Accurate fact stated in",
                "Item 4",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q5": [
                "Accurate fact stated in",
                "Item 5",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q6": [
                "Accurate fact stated in",
                "Item 6",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q7": [
                "Accurate fact stated in",
                "Item 7",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q8": [
                "Accurate fact stated in",
                "Item 8",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q9": [
                "Accurate fact stated in",
                "Item 9",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ],
            "q10": [
                "Accurate fact stated in",
                "Item 10",
                "fact",
                "accurate",
                "true",
                "6:00",
                "water",
                "workshop",
                "morning",
                "reading",
                "learn"
            ]
        },
        "vocabulary": {
            "v1": [
                "Target Vocabulary Term 1",
                "Term 1",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v2": [
                "Target Vocabulary Term 2",
                "Term 2",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v3": [
                "Target Vocabulary Term 3",
                "Term 3",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v4": [
                "Target Vocabulary Term 4",
                "Term 4",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v5": [
                "Target Vocabulary Term 5",
                "Term 5",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v6": [
                "Target Vocabulary Term 6",
                "Term 6",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v7": [
                "Target Vocabulary Term 7",
                "Term 7",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v8": [
                "Target Vocabulary Term 8",
                "Term 8",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v9": [
                "Target Vocabulary Term 9",
                "Term 9",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ],
            "v10": [
                "Target Vocabulary Term 10",
                "Term 10",
                "vocabulary",
                "book",
                "breakfast",
                "joyful",
                "cold",
                "school",
                "education",
                "health",
                "word"
            ]
        },
        "listening": {
            "l1": [
                "Listening sample 1",
                "sample 1",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l2": [
                "Listening sample 2",
                "sample 2",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l3": [
                "Listening sample 3",
                "sample 3",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l4": [
                "Listening sample 4",
                "sample 4",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l5": [
                "Listening sample 5",
                "sample 5",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l6": [
                "Listening sample 6",
                "sample 6",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l7": [
                "Listening sample 7",
                "sample 7",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l8": [
                "Listening sample 8",
                "sample 8",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l9": [
                "Listening sample 9",
                "sample 9",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ],
            "l10": [
                "Listening sample 10",
                "sample 10",
                "welcome",
                "sahaayak",
                "morning",
                "books",
                "knowledge",
                "learning",
                "practice"
            ]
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

    # 1. Reading Score (Dynamic over all questions in set)
    r_correct = 0
    total_r = max(len(reading_key), 1)
    for q_id, valid_opts in reading_key.items():
        user_ans = str(data.reading_answers.get(q_id, "")).strip()
        if any(user_ans.lower() in opt.lower() or opt.lower() in user_ans.lower() for opt in valid_opts):
            r_correct += 1
        elif user_ans:  # partial credit for attempt
            r_correct += 0.5
    raw_reading = round((r_correct / float(total_r)) * 100.0, 1)

    # 2. Writing Score (Evaluated across all prompts in set)
    w_points = 0.0
    writing_dict = data.writing_response if isinstance(data.writing_response, dict) else {"w1": str(data.writing_response)}
    total_w_prompts = max(len(writing_dict), 1)
    points_per_prompt = 100.0 / total_w_prompts
    for w_key, w_val in writing_dict.items():
        w_text = str(w_val).strip()
        if not w_text:
            continue
        words = len(w_text.split())
        if words >= 4:
            w_points += points_per_prompt
        elif words >= 2:
            w_points += points_per_prompt * 0.75
        elif words >= 1:
            w_points += points_per_prompt * 0.5
    raw_writing = round(min(100.0, max(20.0 if any(writing_dict.values()) else 0.0, w_points)), 1)

    # 3. Vocabulary Score (Dynamic over all questions in set)
    v_correct = 0
    total_v = max(len(vocab_key), 1)
    for v_id, valid_opts in vocab_key.items():
        user_ans = str(data.vocabulary_answers.get(v_id, "")).strip()
        if any(user_ans.lower() in opt.lower() or opt.lower() in user_ans.lower() for opt in valid_opts):
            v_correct += 1
        elif user_ans:
            v_correct += 0.5
    raw_vocab = round((v_correct / float(total_v)) * 100.0, 1)

    # 4. Listening Score (Dynamic over all questions in set)
    l_correct = 0
    total_l = max(len(listening_key), 1)
    for l_id, valid_opts in listening_key.items():
        user_ans = str(data.listening_answers.get(l_id, "")).strip()
        if any(user_ans.lower() in opt.lower() or opt.lower() in user_ans.lower() for opt in valid_opts):
            l_correct += 1
        elif user_ans:
            l_correct += 0.5
    raw_listening = round((l_correct / float(total_l)) * 100.0, 1)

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
    level: str = "Beginner",
    language: str = "English"
):
    if level not in ["Beginner", "Intermediate", "Advanced"]:
        level = "Beginner"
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
