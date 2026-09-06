import crypto from 'crypto';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import { query } from '../db/index.js';

export function hashPassword(password) {
  const salt = crypto.randomBytes(16);
  const hash = crypto.pbkdf2Sync(password, salt, 100000, 32, 'sha256');
  return `${salt.toString('hex')}:${hash.toString('hex')}`;
}

export function verifyPassword(plainPassword, storedHash) {
  if (!storedHash) return false;
  try {
    if (storedHash.includes(':')) {
      const [saltHex, hashHex] = storedHash.split(':');
      const salt = Buffer.from(saltHex, 'hex');
      const expectedHash = Buffer.from(hashHex.replace(/^\$/, ''), 'hex');
      const actualHash = crypto.pbkdf2Sync(plainPassword, salt, 100000, expectedHash.length, 'sha256');
      return crypto.timingSafeEqual(actualHash, expectedHash);
    }
    if (storedHash.startsWith('$2a$') || storedHash.startsWith('$2b$')) {
      return bcrypt.compareSync(plainPassword, storedHash);
    }
    return plainPassword === storedHash;
  } catch (e) {
    console.error('Password verification error:', e);
    return false;
  }
}

export const register = async (req, res) => {
  try {
    // Accept both snake_case (from new frontend) and camelCase (legacy) field names
    const fullName = req.body.full_name || req.body.fullName;
    const { email, password } = req.body;
    const nativeLang = req.body.native_language || req.body.nativeLanguage || req.body.preferredLanguage || 'Hindi';

    if (!fullName || !email || !password) {
      return res.status(400).json({ error: 'Full name, email and password are required.' });
    }
    if (password.length < 6) {
      return res.status(400).json({ error: 'Password must be at least 6 characters long.' });
    }

    const userExists = await query('SELECT id FROM users WHERE LOWER(email) = LOWER($1)', [email.trim()]);
    if (userExists.rows.length > 0) {
      return res.status(400).json({ error: 'Email already registered.' });
    }

    const passwordHash = hashPassword(password);

    const insertResult = await query(
      `INSERT INTO users (full_name, email, hashed_password, preferred_language, native_language, learning_language, role, is_onboarded)
       VALUES ($1, $2, $3, $4, $4, 'English', 'Learner', FALSE)
       RETURNING id, full_name, email, role, is_onboarded`,
      [fullName.trim(), email.trim().toLowerCase(), passwordHash, nativeLang]
    );

    const newUser = insertResult.rows[0];
    const token = jwt.sign({ id: newUser.id }, process.env.JWT_SECRET || 'sahaayak-secret-key-123', { expiresIn: '7d' });

    res.status(201).json({
      message: 'User registered successfully.',
      token,
      user: {
        id: newUser.id,
        fullName: newUser.full_name,
        email: newUser.email,
        role: newUser.role,
        isOnboarded: newUser.is_onboarded,
        currentLevel: 'Beginner',
        xp: 0,
        streakDays: 1,
      }
    });
  } catch (error) {
    console.error('Registration error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

export const login = async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password) {
      return res.status(400).json({ error: 'Email and password are required.' });
    }

    const userResult = await query('SELECT * FROM users WHERE LOWER(email) = LOWER($1)', [email.trim()]);
    const user = userResult.rows[0];

    if (!user) {
      return res.status(400).json({ error: 'Invalid email or password.' });
    }

    const storedHash = user.hashed_password || user.password_hash;
    const isMatch = verifyPassword(password, storedHash);
    if (!isMatch) {
      return res.status(401).json({ error: 'Invalid email or password.' });
    }

    const token = jwt.sign({ id: user.id }, process.env.JWT_SECRET || 'sahaayak-secret-key-123', { expiresIn: '7d' });

    res.json({
      token,
      user: {
        id: user.id,
        fullName: user.full_name,
        email: user.email,
        role: user.role || 'Learner',
        age: user.age,
        preferredLanguage: user.preferred_language || user.native_language || 'English',
        learningLanguage: user.learning_language || 'English',
        currentLevel: user.current_level || 'Beginner',
        isOnboarded: user.is_onboarded || false,
        xp: user.xp || 0,
        streakDays: user.streak_days || 1,
        profile_photo: user.profile_photo || user.profile_picture,
      },
    });
  } catch (error) {
    console.error('Login error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

export const getProfile = async (req, res) => {
  try {
    const result = await query(
      `SELECT id, full_name, email, age, preferred_language, learning_language, 
              current_level, is_onboarded, xp, streak_days, role, created_at, profile_photo 
       FROM users WHERE id = $1`,
      [req.user.id]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'User not found.' });
    }

    const u = result.rows[0];
    res.json({
      ...u,
      fullName: u.full_name,
      preferredLanguage: u.preferred_language
    });
  } catch (error) {
    console.error('Profile error:', error);
    res.status(500).json({ error: 'Something went wrong. Please try again.' });
  }
};

export const updateLanguage = async (req, res) => {
  try {
    const { language } = req.body;
    if (!language) {
      return res.status(400).json({ error: 'language is required' });
    }

    await query(
      'UPDATE users SET learning_language = $1 WHERE id = $2',
      [language, req.user.id]
    );

    res.json({ message: 'Language updated successfully', learning_language: language });
  } catch (error) {
    console.error('Update language error:', error);
    res.status(500).json({ error: 'Failed to update language' });
  }
};

export const markOnboarded = async (req, res) => {
  try {
    const { level } = req.body;
    const tier = level || 'Beginner';

    await query(
      'UPDATE users SET is_onboarded = TRUE, current_level = $1 WHERE id = $2',
      [tier, req.user.id]
    );

    // Award "First Steps" badge for completing onboarding
    const badgeCheck = await query(
      "SELECT id FROM achievements WHERE user_id = $1 AND badge_name = 'First Steps'",
      [req.user.id]
    );
    if (badgeCheck.rows.length === 0) {
      await query(
        `INSERT INTO achievements (user_id, badge_name, description, icon) VALUES ($1, $2, $3, $4)`,
        [req.user.id, 'First Steps', 'Completed the onboarding assessment and language setup!', '🌱']
      );
    }

    res.json({ message: 'Onboarding complete', currentLevel: tier, isOnboarded: true });
  } catch (error) {
    console.error('Mark onboarded error:', error);
    res.status(500).json({ error: 'Server error marking onboarding complete.' });
  }
};

export const updateLevel = async (req, res) => {
  try {
    const { level } = req.body;
    if (!level) {
      return res.status(400).json({ error: 'level is required' });
    }
    await query('UPDATE users SET current_level = $1 WHERE id = $2', [level, req.user.id]);
    res.json({ message: 'Level updated successfully', current_level: level });
  } catch (error) {
    console.error('Update level error:', error);
    res.status(500).json({ error: 'Failed to update level' });
  }
};

export const uploadPhoto = async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No file uploaded' });
    }
    const photoUrl = `/uploads/profiles/${req.file.filename}`;
    
    await query('UPDATE users SET profile_photo = $1 WHERE id = $2', [photoUrl, req.user.id]);
    
    res.json({ message: 'Profile photo updated', profile_photo: photoUrl });
  } catch (error) {
    console.error('Upload photo error:', error);
    res.status(500).json({ error: 'Server error uploading photo.' });
  }
};
