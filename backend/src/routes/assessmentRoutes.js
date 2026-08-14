import express from 'express';
import { getAssessments, getAssessmentById, submitAssessment, getResults, getResultById } from '../controllers/assessmentController.js';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();

router.use(authenticateToken); // Protect all assessment routes

router.get('/', getAssessments);
router.get('/:id', getAssessmentById);
router.post('/:id/submit', submitAssessment);

export default router;
