import express from 'express';
import multer from 'multer';
import path from 'path';
import { register, login, getProfile, updateLanguage, updateLevel, markOnboarded, uploadPhoto } from '../controllers/authController.js';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();

const storage = multer.diskStorage({
  destination: (req, file, cb) => cb(null, 'uploads/profiles/'),
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, req.user.id + '-' + uniqueSuffix + path.extname(file.originalname));
  }
});
const upload = multer({ storage });

router.post('/register', register);
router.post('/login', login);
router.get('/profile', authenticateToken, getProfile);
router.post('/update-language', authenticateToken, updateLanguage);
router.post('/update-level', authenticateToken, updateLevel);
router.post('/mark-onboarded', authenticateToken, markOnboarded);
router.post('/upload-photo', authenticateToken, upload.single('photo'), uploadPhoto);

export default router;
