import express from 'express';
import { getResults, getResultById } from '../controllers/assessmentController.js';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();

router.use(authenticateToken);

router.get('/', getResults);
router.get('/:attemptId', getResultById);

export default router;
