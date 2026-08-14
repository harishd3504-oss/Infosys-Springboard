from typing import Dict, Any, List, Optional

class QuizService:
    def generate_quiz_for_lesson(
        self, 
        lesson_title: str, 
        category: str, 
        difficulty: str = "Easy"
    ) -> List[Dict[str, Any]]:
        """
        Generate adaptive quizzes for a lesson.
        Returns a list of quiz items with options, correct answer, and explanation.
        """
        quizzes = []

        if category.lower() in ["alphabet", "words", "basics"]:
            quizzes.append({
                "quiz_type": "mcq",
                "question": f"Which word best matches the basic lesson category '{category}' in English?",
                "options": ["Book", "Running", "Beautifully", "Underneath"],
                "correct_answer": "Book",
                "explanation": "'Book' is a fundamental noun suitable for beginner vocabulary.",
                "difficulty": difficulty
            })
            quizzes.append({
                "quiz_type": "fill_in_blanks",
                "question": "Fill in the missing letter: B _ o k",
                "options": ["o", "a", "e", "u"],
                "correct_answer": "o",
                "explanation": "The word 'Book' is spelled B-O-O-K.",
                "difficulty": difficulty
            })
        elif category.lower() in ["sentences", "grammar"]:
            quizzes.append({
                "quiz_type": "sentence_correction",
                "question": "Identify the grammatically correct sentence:",
                "options": [
                    "She read a book yesterday.",
                    "She reading a book yesterday.",
                    "She readed a book yesterday.",
                    "She books read yesterday."
                ],
                "correct_answer": "She read a book yesterday.",
                "explanation": "'Read' is the correct past tense form of the verb 'read'.",
                "difficulty": difficulty
            })
            quizzes.append({
                "quiz_type": "mcq",
                "question": "What is the subject in the sentence: 'The teacher writes on the board'?",
                "options": ["The teacher", "writes", "on the board", "board"],
                "correct_answer": "The teacher",
                "explanation": "'The teacher' is performing the action, making it the subject.",
                "difficulty": difficulty
            })
        else: # Reading, Conversation, Comprehension
            quizzes.append({
                "quiz_type": "reading_comprehension",
                "question": "Passage: 'Aarav wakes up early at 6 AM every morning to practice reading.' Why does Aarav wake up early?",
                "options": [
                    "To practice reading",
                    "To go to the market",
                    "To watch television",
                    "To sleep longer"
                ],
                "correct_answer": "To practice reading",
                "explanation": "The text explicitly states Aarav wakes up at 6 AM to practice reading.",
                "difficulty": difficulty
            })
            quizzes.append({
                "quiz_type": "mcq",
                "question": "Choose the most polite reply to 'Thank you for your help':",
                "options": [
                    "You are very welcome!",
                    "Why did you ask?",
                    "Goodbye forever.",
                    "No problem not."
                ],
                "correct_answer": "You are very welcome!",
                "explanation": "'You are very welcome!' is the standard polite response to gratitude.",
                "difficulty": difficulty
            })

        return quizzes

quiz_service = QuizService()
