import { query } from '../db/index.js';

export const getDashboardData = async (req, res) => {
  try {
    const userId = req.user.id;

    // User details with premium fields
    const userRes = await query(
      `SELECT full_name, xp, streak_days, current_level, learning_language, preferred_language 
       FROM users WHERE id = $1`,
      [userId]
    );
    const user = userRes.rows[0];

    // Latest assessment
    const latestRes = await query(
      `SELECT a.id, a.score, a.total_marks, a.percentage, a.completed_at, asm.title 
       FROM assessment_attempts a
       JOIN assessments asm ON a.assessment_id = asm.id
       WHERE a.user_id = $1
       ORDER BY a.completed_at DESC LIMIT 1`,
      [userId]
    );

    const assessmentsCount = await query(
      'SELECT COUNT(*) FROM assessment_attempts WHERE user_id = $1',
      [userId]
    );

    // Get in-progress lesson (last started but not completed)
    const inProgressRes = await query(
      `SELECT l.id, l.title, l.description, l.category, l.xp_reward 
       FROM user_progress up
       JOIN lessons l ON up.lesson_id = l.id
       WHERE up.user_id = $1 AND up.status = 'in_progress'
       ORDER BY up.id DESC LIMIT 1`,
      [userId]
    );

    // Get next recommended lesson (not yet started)
    const completedIds = await query(
      "SELECT lesson_id FROM user_progress WHERE user_id = $1 AND status = 'completed'",
      [userId]
    );
    const completedLessonIds = completedIds.rows.map(r => r.lesson_id);

    let recommendedLesson = null;
    if (completedLessonIds.length === 0) {
      // First lesson for this user
      const firstLesson = await query(
        'SELECT id, title, description, category, xp_reward FROM lessons ORDER BY id ASC LIMIT 1'
      );
      recommendedLesson = firstLesson.rows[0] || null;
    } else {
      const notStartedRes = await query(
        `SELECT id, title, description, category, xp_reward FROM lessons 
         WHERE id != ALL($1::int[]) ORDER BY id ASC LIMIT 1`,
        [completedLessonIds]
      );
      recommendedLesson = notStartedRes.rows[0] || null;
    }

    // Badges with icons
    const badgesRes = await query(
      'SELECT badge_name AS name, description, icon, earned_at FROM achievements WHERE user_id = $1 ORDER BY earned_at DESC',
      [userId]
    );

    // Recent activity from completed lessons
    const activityRes = await query(
      `SELECT l.title, up.updated_at AS date, l.xp_reward AS xp
       FROM user_progress up
       JOIN lessons l ON up.lesson_id = l.id
       WHERE up.user_id = $1 AND up.status = 'completed'
       ORDER BY up.id DESC LIMIT 5`,
      [userId]
    );

    res.json({
      user: { fullName: user.full_name },
      xp: user.xp || 0,
      streak_days: user.streak_days || 1,
      current_level: user.current_level || 'Beginner',
      learning_language: user.learning_language || 'English',
      assessments_completed: parseInt(assessmentsCount.rows[0].count, 10),
      latest_assessment: latestRes.rows[0] || null,
      continue_lesson: inProgressRes.rows[0] || null,
      recommended_lesson: recommendedLesson,
      badges: badgesRes.rows,
      recent_activity: activityRes.rows.map(r => ({
        title: r.title,
        date: r.date ? new Date(r.date).toLocaleDateString() : 'Today',
        xp: `+${r.xp} XP`
      }))
    });
  } catch (error) {
    console.error('Dashboard error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};
