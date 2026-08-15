import express from 'express';
import { getAssessments, getAssessmentById, submitAssessment, getResults, getResultById, evaluateOnboarding } from '../controllers/assessmentController.js';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();

router.use(authenticateToken); // Protect all assessment routes

router.post('/evaluate-onboarding', evaluateOnboarding);
router.get('/', getAssessments);
router.get('/:id', getAssessmentById);
router.post('/:id/submit', submitAssessment);

export default router;
