import { query } from '../db/index.js';

const getProficiencyLevel = (percentage) => {
  if (percentage >= 90) return 'Advanced';
  if (percentage >= 75) return 'Intermediate';
  if (percentage >= 50) return 'Beginner';
  return 'Needs Improvement';
};

export const getDashboardData = async (req, res) => {
  try {
    const userId = req.user.id;

    // User details
    const userRes = await query('SELECT full_name FROM users WHERE id = $1', [userId]);
    const fullName = userRes.rows[0].full_name;

    // Latest assessment
    const latestRes = await query(
      `SELECT a.id, a.score, a.total_marks, a.percentage, a.completed_at, asm.title 
       FROM assessment_attempts a
       JOIN assessments asm ON a.assessment_id = asm.id
       WHERE a.user_id = $1
       ORDER BY a.completed_at DESC LIMIT 1`,
      [userId]
    );

    // Assessments completed count
    const countRes = await query('SELECT COUNT(*) FROM assessment_attempts WHERE user_id = $1', [userId]);
    const assessmentsCompleted = parseInt(countRes.rows[0].count, 10);

    let latestAssessment = null;
    if (latestRes.rows.length > 0) {
      const latest = latestRes.rows[0];
      latestAssessment = {
        ...latest,
        proficiencyLevel: getProficiencyLevel(parseFloat(latest.percentage))
      };
    }

    // Get achievements
    const achievementsRes = await query('SELECT badge_name, description, earned_at FROM achievements WHERE user_id = $1 ORDER BY earned_at DESC', [userId]);

    res.json({
      user: { fullName },
      assessmentsCompleted,
      latestAssessment,
      achievements: achievementsRes.rows
    });
  } catch (error) {
    console.error('Dashboard error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};
