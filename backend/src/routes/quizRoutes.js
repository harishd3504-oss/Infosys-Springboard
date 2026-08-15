import express from 'express';
import { query } from '../db/index.js';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();
router.use(authenticateToken);

router.post('/', async (req, res) => {
  try {
    const { quiz_id, user_answer } = req.body;
    const userId = req.user.id;

    if (!quiz_id || !user_answer) {
      return res.status(400).json({ error: 'quiz_id and user_answer are required' });
    }

    // Fetch quiz from database
    const quizRes = await query('SELECT * FROM quizzes WHERE id = $1', [quiz_id]);
    if (quizRes.rows.length === 0) {
      return res.status(404).json({ error: 'Quiz not found' });
    }
    const quiz = quizRes.rows[0];

    const is_correct = (quiz.correct_answer.trim().toLowerCase() === user_answer.trim().toLowerCase());
    const score = is_correct ? 100.0 : 0.0;

    // Record quiz attempt
    const attemptRes = await query(
      `INSERT INTO quiz_attempts (user_id, quiz_id, user_answer, is_correct, score) 
       VALUES ($1, $2, $3, $4, $5) 
       RETURNING id, quiz_id, user_answer, is_correct, score`,
      [userId, quiz_id, user_answer, is_correct, score]
    );

    // If correct, award 10 XP to the user
    if (is_correct) {
      await query('UPDATE users SET xp = COALESCE(xp, 0) + 10 WHERE id = $1', [userId]);

      // Check if they got a perfect quiz achievement
      const achievementCheck = await query(
        "SELECT id FROM achievements WHERE user_id = $1 AND badge_name = 'Quiz Master'",
        [userId]
      );
      if (achievementCheck.rows.length === 0) {
        await query(
          `INSERT INTO achievements (user_id, badge_name, description, icon) 
           VALUES ($1, $2, $3, $4)`,
          [userId, 'Quiz Master', 'Scored 100% on a practice quiz!', '🎯']
        );
      }
    }

    res.json(attemptRes.rows[0]);
  } catch (error) {
    console.error('Error submitting quiz answer:', error);
    res.status(500).json({ error: 'Failed to submit quiz answer' });
  }
});

export default router;
