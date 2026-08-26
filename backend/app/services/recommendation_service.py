"""
Production-Ready Course Recommendation Service.
Features:
- Dynamic AI Provider Abstraction (Groq, Gemini, OpenAI, Mock)
- Centralized Golden Prompt Builder
- Configurable User Level Classification
- Database Integration with DB Candidate Course Verification
- Strict JSON Schema & Course ID Validation
- Deterministic Fallback Recommendation Engine
"""
import json
import logging
import re
from typing import Dict, Any, List, Optional, Union
from sqlalchemy.orm import Session

from app.config import settings
from app.models.models import User, Lesson, UserLesson, Assessment
from app.services.ai_providers import get_ai_provider, AIProviderError

logger = logging.getLogger(__name__)


def calculate_user_level(
    overall_score: float, 
    thresholds: Optional[Dict[str, Any]] = None
) -> str:
    """
    Classify user proficiency level from overall assessment score.
    Configurable threshold support:
      0-39: Beginner
      40-69: Intermediate
      70-100: Advanced
    """
    score = max(0.0, min(100.0, float(overall_score)))

    beginner_max = settings.SCORE_THRESHOLD_BEGINNER_MAX
    intermediate_max = settings.SCORE_THRESHOLD_INTERMEDIATE_MAX

    if thresholds:
        if "beginner_max" in thresholds:
            beginner_max = float(thresholds["beginner_max"])
        if "intermediate_max" in thresholds:
            intermediate_max = float(thresholds["intermediate_max"])
        elif "beginner" in thresholds and isinstance(thresholds["beginner"], (tuple, list)):
            beginner_max = float(thresholds["beginner"][1])
        if "intermediate" in thresholds and isinstance(thresholds["intermediate"], (tuple, list)):
            intermediate_max = float(thresholds["intermediate"][1])

    if score <= beginner_max:
        return "Beginner"
    elif score <= intermediate_max:
        return "Intermediate"
    else:
        return "Advanced"


def build_golden_recommendation_prompt(
    ai_service: str,
    user_id: Any,
    user_level: str,
    overall_assessment_score: float,
    completed_courses: Optional[List[Dict[str, Any]]] = None,
    available_courses: Optional[List[Dict[str, Any]]] = None,
    assessment_breakdown: Optional[Dict[str, Any]] = None,
    user_skills: Optional[List[str]] = None,
    user_interests: Optional[List[str]] = None,
    target_language: str = "English",
    **kwargs
) -> str:
    """
    Construct the standardized Golden Recommendation Prompt for LLM providers.
    Prompt is structured with clear delimiters:
    USER_PROFILE, ASSESSMENT, AVAILABLE_COURSES, OUTPUT_SCHEMA
    """
    completed = completed_courses or []
    candidates = available_courses or []
    breakdown = assessment_breakdown or {}
    skills = user_skills or []
    interests = user_interests or []

    completed_formatted = [
        {"course_id": str(c.get("course_id", c.get("id"))), "course_name": c.get("course_name", c.get("title", ""))}
        for c in completed
    ]

    candidate_formatted = [
        {
            "course_id": str(c.get("course_id", c.get("id"))),
            "course_name": c.get("course_name", c.get("title", "")),
            "category": c.get("category", "General"),
            "difficulty_level": c.get("difficulty_level", c.get("level", "Beginner")),
            "description": c.get("description", ""),
            "duration": c.get("duration", "10 mins"),
            "prerequisites": c.get("prerequisites", [])
        }
        for c in candidates
    ]

    prompt = f"""### SYSTEM INSTRUCTIONS
You are a precision educational curriculum recommendation AI for the Sahaayak Learning Platform.
Your task is to analyze the learner's diagnostic assessment and recommend the best tailored courses from the provided candidate list.

STRICT OPERATIONAL RULES:
1. Return valid JSON ONLY.
2. Do NOT output Markdown code blocks (do not use ```json or ```).
3. Do NOT output any conversational text, preamble, or explanations outside the JSON object.
4. Do NOT invent or hallucinate course IDs or course names.
5. You MUST recommend ONLY courses that appear in the AVAILABLE_COURSES list.
6. Respect the learner's determined level ({user_level}). Beginners MUST receive foundational courses; Intermediate learners receive practical/intermediate courses; Advanced learners receive advanced/mastery courses.
7. Use the overall score ({overall_assessment_score:.1f}/100) and specifically target areas where assessment category scores are weakest.
8. Do NOT recommend any course that appears in the COMPLETED_COURSES list.
9. Respect prerequisites for all recommended courses.
10. For every recommendation, write a concise, encouraging reason explaining how the course addresses their specific assessment score and skill gap.
11. Rank recommendations from highest priority (priority 1) to lowest priority.

### USER_PROFILE
- User ID: {user_id}
- Target Learning Language: {target_language}
- Current Level: {user_level}
- Overall Assessment Score: {overall_assessment_score:.1f}
- Known Skills: {json.dumps(skills)}
- Interests: {json.dumps(interests)}
- COMPLETED_COURSES: {json.dumps(completed_formatted, indent=2)}

### ASSESSMENT
- Overall Diagnostic Score: {overall_assessment_score:.1f}
- Category Breakdown: {json.dumps(breakdown, indent=2)}

### AVAILABLE_COURSES
{json.dumps(candidate_formatted, indent=2)}

### OUTPUT_SCHEMA
You must strictly return a JSON object adhering to this schema:
{{
  "user_id": "{user_id}",
  "overall_score": {overall_assessment_score},
  "user_level": "{user_level.lower()}",
  "recommendations": [
    {{
      "course_id": "EXACT_COURSE_ID_FROM_AVAILABLE_COURSES",
      "course_name": "EXACT_COURSE_NAME_FROM_AVAILABLE_COURSES",
      "priority": 1,
      "reason": "Concise reason explaining why this course helps the user based on assessment scores.",
      "difficulty_level": "beginner | intermediate | advanced"
    }}
  ]
}}
"""
    return prompt.strip()


def get_candidate_courses(
    db: Session, 
    user_id: int, 
    target_language: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Retrieve candidate courses (lessons) from the database, excluding already completed courses.
    """
    completed_lesson_ids = set(
        ul.lesson_id for ul in db.query(UserLesson).filter(
            UserLesson.user_id == user_id,
            UserLesson.status == "completed"
        ).all()
    )

    query = db.query(Lesson)
    if target_language:
        query = query.filter(Lesson.target_language.ilike(target_language.strip()))

    lessons = query.order_by(Lesson.order_index).all()

    candidates: List[Dict[str, Any]] = []
    for l in lessons:
        if l.id in completed_lesson_ids:
            continue
        candidates.append({
            "course_id": str(l.id),
            "course_name": l.title,
            "description": l.description or f"Comprehensive lesson on {l.category} in {l.target_language}.",
            "category": l.category or "General",
            "difficulty_level": (l.level or "Beginner").lower(),
            "skills": [l.category] if l.category else ["General Literacy"],
            "duration": f"{l.estimated_minutes or 10} mins",
            "prerequisites": [],
            "course_url": f"/lessons/{l.id}",
            "status": "available",
            "xp_reward": l.xp_reward or 20,
            "raw_id": l.id
        })

    return candidates


def get_user_assessment_profile(
    db: Session, 
    user_id: int
) -> Optional[Dict[str, Any]]:
    """
    Retrieve user assessment data, score, and determined level.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None

    assessment = db.query(Assessment).filter(
        Assessment.user_id == user_id
    ).order_by(Assessment.created_at.desc()).first()

    if assessment:
        overall_score = float(assessment.total_score or 0.0)
        breakdown = {
            "reading": float(assessment.reading_score or 0.0),
            "writing": float(assessment.writing_score or 0.0),
            "vocabulary": float(assessment.vocabulary_score or 0.0),
            "listening": float(assessment.listening_score or 0.0),
            "speaking": float(assessment.speaking_score or 0.0),
            "pronunciation": float(assessment.pronunciation_score or 0.0),
        }
        level = calculate_user_level(overall_score)
    else:
        # Fallback based on user's current record or zero-state
        level = user.current_level or "Beginner"
        overall_score = 30.0 if level.lower() == "beginner" else (60.0 if level.lower() == "intermediate" else 85.0)
        breakdown = {
            "reading": overall_score,
            "writing": overall_score,
            "vocabulary": overall_score,
            "listening": overall_score,
            "speaking": overall_score
        }

    return {
        "user_id": user.id,
        "full_name": user.full_name,
        "learning_language": user.learning_language or "English",
        "native_language": user.native_language or "Hindi",
        "overall_score": overall_score,
        "user_level": level,
        "breakdown": breakdown,
        "skills": [user.learning_language, "Language Fundamentals"],
        "interests": ["Literacy", "Conversation", "Daily Vocabulary"]
    }


def validate_recommendation_response(
    raw_response: str,
    candidate_courses: List[Dict[str, Any]],
    user_id: Any,
    overall_score: float,
    user_level: str
) -> Dict[str, Any]:
    """
    Strict validation of AI JSON output:
    1. Strips markdown fences if present.
    2. Validates JSON syntax.
    3. Enforces valid course IDs that MUST exist in candidate_courses.
    4. Eliminates duplicate courses and enforces valid priority sequence.
    """
    cleaned = raw_response.strip()
    # Strip markdown fences if returned
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.strip()

    try:
        parsed = json.loads(cleaned)
    except Exception as e:
        raise ValueError(f"AI response is not valid JSON: {str(e)}") from e

    if not isinstance(parsed, dict):
        raise ValueError("AI JSON response root must be a dictionary.")

    raw_recs = parsed.get("recommendations")
    if not isinstance(raw_recs, list):
        raise ValueError("Missing or invalid 'recommendations' list in AI response.")

    # Build lookup map of candidates by str(course_id) and course_name
    candidate_map: Dict[str, Dict[str, Any]] = {}
    candidate_name_map: Dict[str, Dict[str, Any]] = {}
    for c in candidate_courses:
        cid = str(c.get("course_id", c.get("id", ""))).strip()
        candidate_map[cid] = c
        candidate_name_map[str(c.get("course_name", c.get("title", ""))).strip().lower()] = c

    validated_recs: List[Dict[str, Any]] = []
    seen_ids = set()

    for idx, item in enumerate(raw_recs):
        if not isinstance(item, dict):
            continue

        raw_cid = str(item.get("course_id", "")).strip()
        raw_name = str(item.get("course_name", "")).strip()

        # Match against DB candidate courses
        matched_candidate = candidate_map.get(raw_cid)
        if not matched_candidate and raw_name.lower() in candidate_name_map:
            matched_candidate = candidate_name_map[raw_name.lower()]

        if not matched_candidate:
            logger.warning(f"Rejecting hallucinated/invalid course_id '{raw_cid}' from AI recommendations.")
            continue

        matched_cid = str(matched_candidate.get("course_id", matched_candidate.get("id")))
        if matched_cid in seen_ids:
            continue
        seen_ids.add(matched_cid)

        priority = item.get("priority")
        if not isinstance(priority, int) or priority <= 0:
            priority = len(validated_recs) + 1

        reason = str(item.get("reason", "")).strip()
        if not reason:
            reason = f"Recommended to enhance your {matched_candidate.get('category', 'skills')} based on diagnostic score {overall_score:.0f}%."

        diff_level = str(item.get("difficulty_level", matched_candidate.get("difficulty_level", user_level))).lower()

        validated_recs.append({
            "course_id": matched_cid,
            "course_name": matched_candidate.get("course_name", matched_candidate.get("title", raw_name)),
            "priority": priority,
            "reason": reason,
            "difficulty_level": diff_level
        })

    if not validated_recs:
        raise ValueError("No valid database candidate courses found in AI recommendations.")

    # Sort strictly by priority
    validated_recs.sort(key=lambda x: x["priority"])
    # Re-index sequential priorities
    for i, r in enumerate(validated_recs):
        r["priority"] = i + 1

    return {
        "user_id": str(user_id),
        "overall_score": round(float(overall_score), 1),
        "user_level": user_level.lower(),
        "recommendations": validated_recs
    }


def fallback_recommendations(
    user_id: Any,
    overall_score: float,
    user_level: str,
    candidate_courses: List[Dict[str, Any]],
    assessment_breakdown: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Deterministic rule-based recommendation fallback when AI provider is unreachable or invalid:
    1. Filters candidate courses matching user level.
    2. Prioritizes categories with lower scores in diagnostic breakdown.
    3. Ranks and outputs compliant JSON structure.
    """
    level_clean = user_level.capitalize()
    breakdown = assessment_breakdown or {}

    # Sort weak categories (lowest score first)
    weak_categories = sorted(
        breakdown.items(), 
        key=lambda kv: float(kv[1]) if isinstance(kv[1], (int, float)) else 100.0
    )
    weak_category_names = [k.lower() for k, v in weak_categories]

    level_candidates = [
        c for c in candidate_courses 
        if c.get("difficulty_level", "").lower() == level_clean.lower()
    ]
    other_candidates = [
        c for c in candidate_courses 
        if c.get("difficulty_level", "").lower() != level_clean.lower()
    ]

    # Combine: preferred level candidates first
    ordered_pool = level_candidates + other_candidates

    # Score candidates based on weak category alignment
    def rank_score(c: Dict[str, Any]) -> int:
        cat = str(c.get("category", "")).lower()
        for idx, weak_cat in enumerate(weak_category_names):
            if weak_cat in cat or cat in weak_cat:
                return idx
        return len(weak_category_names) + 1

    ordered_pool.sort(key=rank_score)

    selected = ordered_pool[:4] if ordered_pool else candidate_courses[:4]

    recommendations = []
    for idx, c in enumerate(selected):
        cid = str(c.get("course_id", c.get("id")))
        cname = c.get("course_name", c.get("title", f"Course {cid}"))
        cat = c.get("category", "General")
        diff = (c.get("difficulty_level", c.get("level", level_clean))).lower()

        reason = (
            f"Targeted to strengthen your {cat} skills, tailored for your "
            f"{level_clean} placement (diagnostic score: {overall_score:.0f}%)."
        )

        recommendations.append({
            "course_id": cid,
            "course_name": cname,
            "priority": idx + 1,
            "reason": reason,
            "difficulty_level": diff
        })

    return {
        "user_id": str(user_id),
        "overall_score": round(float(overall_score), 1),
        "user_level": level_clean.lower(),
        "recommendations": recommendations
    }


class AIRecommendationService:
    """
    Centralized Recommendation Engine providing AI & Fallback Course Recommendations.
    """

    def generate_ai_recommendations(
        self,
        db: Session,
        user_id: int,
        ai_service: Optional[str] = None,
        target_language: Optional[str] = None,
        thresholds: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute full recommendation pipeline:
        1. Fetch user & assessment data from database
        2. Calculate score & determine user level
        3. Fetch candidate courses from DB
        4. Build golden recommendation prompt
        5. Call selected AI provider
        6. Validate & filter JSON output against DB courses
        7. Gracefully fallback on error
        """
        user_profile = get_user_assessment_profile(db, user_id)
        if not user_profile:
            raise ValueError(f"User with ID {user_id} not found in database.")

        lang = target_language or user_profile["learning_language"]
        overall_score = user_profile["overall_score"]
        user_level = calculate_user_level(overall_score, thresholds=thresholds)

        candidate_courses = get_candidate_courses(db, user_id=user_id, target_language=lang)

        if not candidate_courses:
            # If no specific language courses found, fetch general candidate courses
            candidate_courses = get_candidate_courses(db, user_id=user_id, target_language=None)

        if not candidate_courses:
            # Empty fallback when no courses in DB
            return {
                "user_id": str(user_id),
                "overall_score": overall_score,
                "user_level": user_level.lower(),
                "recommendations": []
            }

        provider_name = ai_service or settings.AI_SERVICE or settings.AI_PROVIDER or "openai"
        logger.info(
            f"Generating course recommendations for user_id={user_id}, "
            f"level={user_level}, score={overall_score}, provider={provider_name}"
        )

        try:
            provider = get_ai_provider(provider_name)
            prompt = build_golden_recommendation_prompt(
                ai_service=provider.provider_name,
                user_id=user_id,
                user_level=user_level,
                overall_assessment_score=overall_score,
                available_courses=candidate_courses,
                assessment_breakdown=user_profile["breakdown"],
                user_skills=user_profile["skills"],
                user_interests=user_profile["interests"],
                target_language=lang
            )

            raw_ai_response = provider.generate(prompt)
            validated = validate_recommendation_response(
                raw_response=raw_ai_response,
                candidate_courses=candidate_courses,
                user_id=user_id,
                overall_score=overall_score,
                user_level=user_level
            )
            logger.info(f"Successfully generated and validated {len(validated['recommendations'])} AI recommendations.")
            result = validated
        except Exception as e:
            logger.warning(f"AI Provider recommendation failed or returned invalid output ({str(e)}). Engaging deterministic fallback.")
            result = fallback_recommendations(
                user_id=user_id,
                overall_score=overall_score,
                user_level=user_level,
                candidate_courses=candidate_courses,
                assessment_breakdown=user_profile["breakdown"]
            )

        # Attach backward-compatible helper fields for legacy frontend
        result["recommended_lessons"] = [
            {
                "id": int(r["course_id"]) if str(r["course_id"]).isdigit() else r["course_id"],
                "title": r["course_name"],
                "category": r.get("category", "Language"),
                "level": r["difficulty_level"].capitalize(),
                "reason": r["reason"],
                "difficulty_level": r["difficulty_level"],
                "content": r["reason"]
            }
            for r in result["recommendations"]
        ]
        result["focus_areas"] = [f"{r['course_name']} ({r['difficulty_level']})" for r in result["recommendations"][:3]]
        result["adaptive_notes"] = f"Personalized curriculum for {user_level} level learner (Score: {overall_score:.0f}%)."
        result["proficiency"] = user_level
        result["difficulty_target"] = user_level.lower()

        return result

    # --- Backward compatibility method for existing internal routes ---
    def generate_recommendations(
        self, 
        level: str, 
        target_language: str, 
        assessment_details: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Legacy recommendation generator for static learning path templates.
        """
        level_clean = level.capitalize() if level else "Beginner"
        
        if level_clean == "Beginner":
            focus_areas = ["Alphabet Mastery", "Basic Sight Words", "Simple Sentence Structure"]
            notes = "Focusing on fundamental letter-sound recognition and high-frequency daily vocabulary."
            path_structure = [
                {"category": "Alphabet", "description": "Master letter shapes and basic phonics sound association."},
                {"category": "Words", "description": "Learn daily essential vocabulary with visual cues."},
                {"category": "Sentences", "description": "Construct simple 3 to 4 word sentences."},
                {"category": "Reading", "description": "Read short guided passages with audio assistance."},
                {"category": "Conversation", "description": "Practice basic greetings and common everyday dialogue."}
            ]
        elif level_clean == "Intermediate":
            focus_areas = ["Grammar Foundations", "Expanded Vocabulary", "Listening Comprehension", "Speech Fluency"]
            notes = "Targeting functional reading fluency, correct tense usage, and natural speaking confidence."
            path_structure = [
                {"category": "Grammar", "description": "Understand verbs, tenses, and sentence punctuation rules."},
                {"category": "Vocabulary", "description": "Explore contextual vocabulary for work, health, and civic life."},
                {"category": "Listening", "description": "Listen to audio clips and answer comprehension questions."},
                {"category": "Speaking", "description": "Perform 30-second speech exercises with real-time feedback."}
            ]
        else:  # Advanced
            focus_areas = ["Fluid Conversation", "Writing & Syntax", "Reading Comprehension", "Public Speaking"]
            notes = "Refining complex reading passages, formal writing skills, and nuanced speech articulation."
            path_structure = [
                {"category": "Conversation", "description": "Engage in nuanced dialogue on diverse topics."},
                {"category": "Writing", "description": "Write clear paragraphs, letters, and digital forms."},
                {"category": "Comprehension", "description": "Analyze newspaper articles, notices, and stories."}
            ]

        return {
            "assigned_level": level_clean,
            "target_language": target_language,
            "focus_areas": focus_areas,
            "adaptive_notes": notes,
            "path_structure": path_structure
        }


recommendation_service = AIRecommendationService()
