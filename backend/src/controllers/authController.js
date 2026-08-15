import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import { query } from '../db/index.js';

export const register = async (req, res) => {
  try {
    const { fullName, email, password, age, preferredLanguage } = req.body;

    if (!fullName || !email || !password || !age || !preferredLanguage) {
      return res.status(400).json({ error: 'All fields are required.' });
    }
    if (password.length < 8) {
      return res.status(400).json({ error: 'Password must be at least 8 characters long.' });
    }
    if (age <= 0) {
      return res.status(400).json({ error: 'Age must be a valid positive number.' });
    }

    const userExists = await query('SELECT id FROM users WHERE email = $1', [email]);
    if (userExists.rows.length > 0) {
      return res.status(400).json({ error: 'Email already registered.' });
    }

    const salt = await bcrypt.genSalt(10);
    const passwordHash = await bcrypt.hash(password, salt);

    await query(
      `INSERT INTO users (full_name, email, password_hash, age, preferred_language) 
       VALUES ($1, $2, $3, $4, $5)`,
      [fullName, email, passwordHash, age, preferredLanguage]
    );

    res.status(201).json({ message: 'User registered successfully.' });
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

    const result = await query('SELECT * FROM users WHERE email = $1', [email]);
    const userResult = await query('SELECT * FROM users WHERE email = $1', [email]);
    const user = userResult.rows[0];

    if (!user) {
      return res.status(400).json({ error: 'Invalid email or password.' });
    }

    const isMatch = await bcrypt.compare(password, user.password_hash);
    if (!isMatch) {
      return res.status(401).json({ error: 'Invalid email or password.' });
    }

    const token = jwt.sign({ id: user.id }, process.env.JWT_SECRET, { expiresIn: '7d' });

    res.json({
      token,
      user: {
        id: user.id,
        fullName: user.full_name,
        email: user.email,
        role: user.role,
        age: user.age,
        preferredLanguage: user.preferred_language,
        learningLanguage: user.learning_language,
        currentLevel: user.current_level,
        isOnboarded: user.is_onboarded,
        xp: user.xp,
        streakDays: user.streak_days,
        profile_photo: user.profile_photo,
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
