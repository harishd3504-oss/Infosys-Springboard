import { query } from '../db/index.js';

export const getAssessments = async (req, res) => {
  try {
    const result = await query('SELECT id, title, description, language, total_questions, created_at FROM assessments ORDER BY id ASC');
    res.json(result.rows);
  } catch (error) {
    console.error('Get assessments error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

export const getAssessmentById = async (req, res) => {
  try {
    const { id } = req.params;
    const assessmentResult = await query('SELECT * FROM assessments WHERE id = $1', [id]);
    
    if (assessmentResult.rows.length === 0) {
      return res.status(404).json({ error: 'Assessment not found' });
    }

    const questionsResult = await query(
      'SELECT id, question_text, question_type, option_a, option_b, option_c, option_d, marks FROM questions WHERE assessment_id = $1 ORDER BY id ASC',
      [id]
    );

    res.json({
      ...assessmentResult.rows[0],
      questions: questionsResult.rows
    });
  } catch (error) {
    console.error('Get assessment error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

const getProficiencyLevel = (percentage) => {
  if (percentage >= 90) return 'Advanced';
  if (percentage >= 75) return 'Intermediate';
  if (percentage >= 50) return 'Beginner';
  return 'Needs Improvement';
};

export const submitAssessment = async (req, res) => {
  try {
    const { id } = req.params;
    const { answers } = req.body; // { questionId: 'A' }
    const userId = req.user.id;

    // Check if assessment exists
    const assessmentRes = await query('SELECT * FROM assessments WHERE id = $1', [id]);
    if (assessmentRes.rows.length === 0) {
      return res.status(404).json({ error: 'Assessment not found' });
    }

    // Get correct answers
    const questionsRes = await query('SELECT id, correct_answer, marks FROM questions WHERE assessment_id = $1', [id]);
    const questions = questionsRes.rows;

    let score = 0;
    let totalMarks = 0;
    const answerRecords = [];

    questions.forEach(q => {
      totalMarks += q.marks;
      const selectedAnswer = answers[q.id];
      const isCorrect = selectedAnswer === q.correct_answer;
      const marksObtained = isCorrect ? q.marks : 0;
      
      score += marksObtained;

      answerRecords.push({
        questionId: q.id,
        selectedAnswer: selectedAnswer || null,
        correctAnswer: q.correct_answer,
        isCorrect,
        marksObtained
      });
    });

    const percentage = (score / totalMarks) * 100;
    const level = getProficiencyLevel(percentage);

    // Save attempt
    const attemptRes = await query(
      `INSERT INTO assessment_attempts (user_id, assessment_id, score, total_marks, percentage) 
       VALUES ($1, $2, $3, $4, $5) RETURNING id`,
      [userId, id, score, totalMarks, percentage]
    );
    const attemptId = attemptRes.rows[0].id;

    // Save individual answers
    for (const record of answerRecords) {
      await query(
        `INSERT INTO assessment_answers (attempt_id, question_id, selected_answer, correct_answer, is_correct, marks_obtained)
         VALUES ($1, $2, $3, $4, $5, $6)`,
        [attemptId, record.questionId, record.selectedAnswer, record.correctAnswer, record.isCorrect, record.marksObtained]
      );
    }

    res.json({
      attemptId,
      score,
      totalMarks,
      percentage: percentage.toFixed(2),
      proficiencyLevel: level
    });
  } catch (error) {
    console.error('Submit assessment error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

export const getResultById = async (req, res) => {
  try {
    const { attemptId } = req.params;
    const userId = req.user.id;

    const attemptRes = await query(
      `SELECT a.*, asm.title 
       FROM assessment_attempts a
       JOIN assessments asm ON a.assessment_id = asm.id
       WHERE a.id = $1 AND a.user_id = $2`, 
      [attemptId, userId]
    );

    if (attemptRes.rows.length === 0) {
      return res.status(404).json({ error: 'Result not found' });
    }

    const attempt = attemptRes.rows[0];
    const level = getProficiencyLevel(parseFloat(attempt.percentage));

    // Get answers details to show correct/incorrect count
    const answersRes = await query(
      'SELECT is_correct FROM assessment_answers WHERE attempt_id = $1',
      [attemptId]
    );

    const correctAnswers = answersRes.rows.filter(a => a.is_correct).length;
    const incorrectAnswers = answersRes.rows.filter(a => !a.is_correct).length;

    res.json({
      ...attempt,
      proficiencyLevel: level,
      correctAnswers,
      incorrectAnswers
    });
  } catch (error) {
    console.error('Get result error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

export const getResults = async (req, res) => {
  try {
    const userId = req.user.id;
    const result = await query(
      `SELECT a.id, a.score, a.total_marks, a.percentage, a.completed_at, asm.title 
       FROM assessment_attempts a
       JOIN assessments asm ON a.assessment_id = asm.id
       WHERE a.user_id = $1
       ORDER BY a.completed_at DESC`,
      [userId]
    );
    res.json(result.rows);
  } catch (error) {
    console.error('Get results error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

export const evaluateOnboarding = async (req, res) => {
  try {
    const { target_language, reading_answers, writing_response, vocabulary_answers, listening_answers, pronunciation_score_input } = req.body;
    
    // Mock answer keys
    const readingKeys = { q1: "To read and walk", q2: "6:00 AM", q3: "Warm water", q4: "News passage", q5: "Community workshop" };
    const vocabKeys = { v1: "Book", v2: "Breakfast", v3: "Joyful", v4: "Cold", v5: "School" };
    const listeningKeys = { l1: "Welcome to Sahaayak", l2: "Excited", l3: "Learning", l4: "Students", l5: "Start reading" };
    
    let rScore = 0; let vScore = 0; let lScore = 0; let wScore = 0;
    
    Object.keys(readingKeys).forEach(k => { if (reading_answers?.[k] === readingKeys[k]) rScore += 20; });
    Object.keys(vocabKeys).forEach(k => { if (vocabulary_answers?.[k] === vocabKeys[k]) vScore += 20; });
    Object.keys(listeningKeys).forEach(k => { if (listening_answers?.[k] === listeningKeys[k]) lScore += 20; });
    
    // writing score based on length of responses (mock evaluation)
    Object.keys(writing_response || {}).forEach(k => { if (writing_response[k]?.length > 5) wScore += 20; });

    const pScore = parseFloat(pronunciation_score_input) || 0;
    const overallScore = (rScore + vScore + lScore + wScore + pScore) / 5;

    let assignedLevel = 'Beginner';
    if (overallScore >= 80) assignedLevel = 'Advanced';
    else if (overallScore >= 50) assignedLevel = 'Intermediate';

    res.json({
      scores: {
        reading: rScore,
        writing: wScore,
        vocabulary: vScore,
        listening: lScore,
        speaking: pScore
      },
      overallScore: overallScore.toFixed(2),
      assigned_level: assignedLevel,
      message: 'Assessment completed successfully!'
    });
  } catch (err) {
    console.error('Evaluate onboarding error:', err);
    res.status(500).json({ error: 'Evaluation failed.' });
  }
};
