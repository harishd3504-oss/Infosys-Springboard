import { query } from '../db/index.js';

// Helper function to map proficiency to difficulty level
const mapProficiencyToDifficulty = (proficiency) => {
  switch (proficiency) {
    case 'Needs Improvement':
      return 'Beginner';
    case 'Intermediate':
      return 'Intermediate';
    case 'Advanced':
    case 'Expert':
      return 'Advanced';
    default:
      return 'Beginner';
  }
};

export const getRecommendations = async (req, res) => {
  try {
    const userId = req.user.id;

    // Get the user's latest assessment proficiency
    const assessmentRes = await query(
      `SELECT percentage FROM assessment_attempts 
       WHERE user_id = $1 
       ORDER BY completed_at DESC LIMIT 1`,
      [userId]
    );

    let proficiency = 'Needs Improvement';
    if (assessmentRes.rows.length > 0) {
      const percentage = assessmentRes.rows[0].percentage;
      if (percentage >= 80) proficiency = 'Expert';
      else if (percentage >= 60) proficiency = 'Advanced';
      else if (percentage >= 40) proficiency = 'Intermediate';
    }

    const difficulty = mapProficiencyToDifficulty(proficiency);

    // Fetch lessons matching the difficulty, and also join user_progress to see if completed
    const lessonsRes = await query(
      `SELECT l.id, l.title, l.content, l.difficulty_level, l.language, up.status 
       FROM lessons l
       LEFT JOIN user_progress up ON l.id = up.lesson_id AND up.user_id = $1
       WHERE l.difficulty_level = $2`,
      [userId, difficulty]
    );

    res.json({
      proficiency,
      difficulty_target: difficulty,
      recommendations: lessonsRes.rows
    });
  } catch (error) {
    console.error('Error fetching recommendations:', error);
    res.status(500).json({ error: 'Failed to fetch recommendations' });
  }
};

export const getLesson = async (req, res) => {
  try {
    const { id } = req.params;
    const lessonRes = await query('SELECT * FROM lessons WHERE id = $1', [id]);
    if (lessonRes.rows.length === 0) {
      return res.status(404).json({ error: 'Lesson not found' });
    }
    res.json(lessonRes.rows[0]);
  } catch (error) {
    console.error('Error fetching lesson:', error);
    res.status(500).json({ error: 'Failed to fetch lesson' });
  }
};

export const completeLesson = async (req, res) => {
  try {
    const userId = req.user.id;
    const { id } = req.params;
    const { score } = req.body; // e.g. for voice learning accuracy

    // Record progress
    await query(
      `INSERT INTO user_progress (user_id, lesson_id, status, score) 
       VALUES ($1, $2, 'completed', $3)`,
      [userId, id, score || 0]
    );

    // Gamification check: Award "Voice Master" if score > 80
    if (score && score >= 80) {
      // check if they already have it
      const badgeRes = await query(
        `SELECT id FROM achievements WHERE user_id = $1 AND badge_name = 'Voice Master'`,
        [userId]
      );
      if (badgeRes.rows.length === 0) {
        await query(
          `INSERT INTO achievements (user_id, badge_name, description) VALUES ($1, $2, $3)`,
          [userId, 'Voice Master', 'Scored 80% or higher on a voice learning exercise']
        );
      }
    }

    // Gamification check: Award "First Lesson" if this is their first completed lesson
    const totalRes = await query(`SELECT count(*) as count FROM user_progress WHERE user_id = $1`, [userId]);
    if (parseInt(totalRes.rows[0].count) === 1) {
      await query(
        `INSERT INTO achievements (user_id, badge_name, description) VALUES ($1, $2, $3)`,
        [userId, 'First Steps', 'Completed your first recommended lesson']
      );
    }

    res.json({ message: 'Lesson completed successfully' });
  } catch (error) {
    console.error('Error completing lesson:', error);
    res.status(500).json({ error: 'Failed to complete lesson' });
  }
};
