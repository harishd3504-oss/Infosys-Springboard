import express from 'express';
import { getLessons, getRecommendations, getLesson, completeLesson } from '../controllers/lessonController.js';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();

router.use(authenticateToken);

router.get('/', getLessons);
router.get('/recommendations', getRecommendations);
router.get('/:id', getLesson);
router.post('/:id/complete', completeLesson);

export default router;
