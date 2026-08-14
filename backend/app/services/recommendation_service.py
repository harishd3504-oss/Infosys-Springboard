from typing import Dict, Any, List

class RecommendationService:
    def generate_recommendations(
        self, 
        level: str, 
        target_language: str, 
        assessment_details: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate adaptive learning path recommendations based on level and weak skill areas.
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
        else: # Advanced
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

recommendation_service = RecommendationService()
