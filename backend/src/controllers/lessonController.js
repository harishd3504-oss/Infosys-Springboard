import { query } from '../db/index.js';

// Helper function to map proficiency to difficulty level
const mapProficiencyToDifficulty = (proficiency) => {
  switch (proficiency) {
    case 'Needs Improvement': return 'Beginner';
    case 'Intermediate': return 'Intermediate';
    case 'Advanced':
    case 'Expert': return 'Advanced';
    default: return 'Beginner';
  }
};

export const getLessons = async (req, res) => {
  try {
    const { category } = req.query;
    let sql = `SELECT id, title, content, difficulty_level, language, category, 
                      xp_reward, description, reading_material, examples, vocabulary_cards
               FROM lessons`;
    const params = [];
    if (category) {
      sql += ' WHERE category = $1';
      params.push(category);
    }
    sql += ' ORDER BY id ASC';

    const result = await query(sql, params);
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching lessons:', error);
    res.status(500).json({ error: 'Failed to fetch lessons' });
  }
};

export const getRecommendations = async (req, res) => {
  try {
    const userId = req.user.id;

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

    const lessonsRes = await query(
      `SELECT l.id, l.title, l.content, l.difficulty_level, l.language, l.category, 
              l.xp_reward, l.description, up.status 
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
    const userId = req.user.id;

    const lessonRes = await query('SELECT * FROM lessons WHERE id = $1', [id]);
    if (lessonRes.rows.length === 0) {
      return res.status(404).json({ error: 'Lesson not found' });
    }
    const lesson = lessonRes.rows[0];

    // Get quizzes for this lesson
    const quizzesRes = await query(
      'SELECT id, question, options, correct_answer, explanation FROM quizzes WHERE lesson_id = $1',
      [id]
    );

    // Get user progress for this lesson
    const progressRes = await query(
      "SELECT status FROM user_progress WHERE user_id = $1 AND lesson_id = $2 ORDER BY id DESC LIMIT 1",
      [userId, id]
    );

    res.json({
      ...lesson,
      quizzes: quizzesRes.rows,
      user_progress: progressRes.rows[0] || null
    });
  } catch (error) {
    console.error('Error fetching lesson:', error);
    res.status(500).json({ error: 'Failed to fetch lesson' });
  }
};

export const completeLesson = async (req, res) => {
  try {
    const userId = req.user.id;
    const { id } = req.params;
    const { score } = req.body;

    // Upsert user progress
    const existing = await query(
      "SELECT id FROM user_progress WHERE user_id = $1 AND lesson_id = $2",
      [userId, id]
    );

    if (existing.rows.length > 0) {
      await query(
        "UPDATE user_progress SET status = 'completed', score = $1 WHERE user_id = $2 AND lesson_id = $3",
        [score || 100, userId, id]
      );
    } else {
      await query(
        `INSERT INTO user_progress (user_id, lesson_id, status, score) 
         VALUES ($1, $2, 'completed', $3)`,
        [userId, id, score || 100]
      );
    }

    // Award XP from lesson
    const lessonRes = await query('SELECT xp_reward FROM lessons WHERE id = $1', [id]);
    const xpReward = lessonRes.rows[0]?.xp_reward || 20;
    await query('UPDATE users SET xp = COALESCE(xp, 0) + $1 WHERE id = $2', [xpReward, userId]);

    // Award "Voice Master" badge if score >= 80
    if (score && score >= 80) {
      const badgeRes = await query(
        `SELECT id FROM achievements WHERE user_id = $1 AND badge_name = 'Voice Master'`,
        [userId]
      );
      if (badgeRes.rows.length === 0) {
        await query(
          `INSERT INTO achievements (user_id, badge_name, description, icon) VALUES ($1, $2, $3, $4)`,
          [userId, 'Voice Master', 'Scored 80% or higher on a voice learning exercise', '🎤']
        );
      }
    }

    // Award "First Steps" for first completed lesson
    const totalRes = await query(
      `SELECT count(*) as count FROM user_progress WHERE user_id = $1 AND status = 'completed'`,
      [userId]
    );
    if (parseInt(totalRes.rows[0].count) === 1) {
      const fsBadge = await query(
        `SELECT id FROM achievements WHERE user_id = $1 AND badge_name = 'First Steps'`,
        [userId]
      );
      if (fsBadge.rows.length === 0) {
        await query(
          `INSERT INTO achievements (user_id, badge_name, description, icon) VALUES ($1, $2, $3, $4)`,
          [userId, 'First Steps', 'Completed your first lesson!', '🌱']
        );
      }
    }

    res.json({ message: 'Lesson completed successfully', xp_awarded: xpReward });
  } catch (error) {
    console.error('Error completing lesson:', error);
    res.status(500).json({ error: 'Failed to complete lesson' });
  }
};
