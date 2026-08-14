-- Sahaayak AI Literacy Platform PostgreSQL Initial Schema

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    native_language VARCHAR(50) DEFAULT 'Hindi',
    learning_language VARCHAR(50) DEFAULT 'English',
    role VARCHAR(50) DEFAULT 'Learner',
    current_level VARCHAR(50) DEFAULT 'Beginner',
    is_onboarded BOOLEAN DEFAULT FALSE,
    xp INTEGER DEFAULT 0,
    streak_days INTEGER DEFAULT 1,
    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS admins (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    permissions JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lessons (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    target_language VARCHAR(50) NOT NULL,
    native_language VARCHAR(50) DEFAULT 'Hindi',
    level VARCHAR(50) DEFAULT 'Beginner',
    category VARCHAR(50) DEFAULT 'Alphabet',
    order_index INTEGER DEFAULT 1,
    reading_material TEXT,
    examples JSONB DEFAULT '[]',
    vocabulary_cards JSONB DEFAULT '[]',
    xp_reward INTEGER DEFAULT 20,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_lessons (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    lesson_id INTEGER REFERENCES lessons(id) ON DELETE CASCADE,
    status VARCHAR(50) DEFAULT 'in_progress',
    score FLOAT DEFAULT 0.0,
    completed_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS assessments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    target_language VARCHAR(50) NOT NULL,
    reading_score FLOAT DEFAULT 0.0,
    writing_score FLOAT DEFAULT 0.0,
    vocabulary_score FLOAT DEFAULT 0.0,
    listening_score FLOAT DEFAULT 0.0,
    speaking_score FLOAT DEFAULT 0.0,
    pronunciation_score FLOAT DEFAULT 0.0,
    total_score FLOAT DEFAULT 0.0,
    assigned_level VARCHAR(50) DEFAULT 'Beginner',
    details JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS learning_paths (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    target_language VARCHAR(50) NOT NULL,
    assigned_level VARCHAR(50) DEFAULT 'Beginner',
    modules JSONB DEFAULT '[]',
    current_module_index INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS quizzes (
    id SERIAL PRIMARY KEY,
    lesson_id INTEGER REFERENCES lessons(id) ON DELETE CASCADE,
    quiz_type VARCHAR(50) DEFAULT 'mcq',
    question TEXT NOT NULL,
    options JSONB DEFAULT '[]',
    correct_answer VARCHAR(255) NOT NULL,
    explanation TEXT,
    difficulty VARCHAR(50) DEFAULT 'Easy'
);

CREATE TABLE IF NOT EXISTS quiz_attempts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    quiz_id INTEGER REFERENCES quizzes(id) ON DELETE CASCADE,
    user_answer VARCHAR(255) NOT NULL,
    is_correct BOOLEAN DEFAULT FALSE,
    score FLOAT DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS voice_recordings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    lesson_id INTEGER REFERENCES lessons(id) ON DELETE SET NULL,
    target_text TEXT NOT NULL,
    transcribed_text TEXT,
    pronunciation_score FLOAT DEFAULT 0.0,
    accuracy_score FLOAT DEFAULT 0.0,
    fluency_score FLOAT DEFAULT 0.0,
    overall_score FLOAT DEFAULT 0.0,
    feedback TEXT,
    audio_path VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS progress_reports (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    lessons_completed INTEGER DEFAULT 0,
    quizzes_taken INTEGER DEFAULT 0,
    avg_quiz_score FLOAT DEFAULT 0.0,
    avg_speaking_score FLOAT DEFAULT 0.0,
    reading_proficiency FLOAT DEFAULT 0.0,
    writing_proficiency FLOAT DEFAULT 0.0,
    listening_proficiency FLOAT DEFAULT 0.0,
    speaking_proficiency FLOAT DEFAULT 0.0,
    xp_earned INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS achievements (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    icon VARCHAR(10) DEFAULT '🌟',
    xp_reward INTEGER DEFAULT 50
);

CREATE TABLE IF NOT EXISTS user_achievements (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    achievement_id INTEGER REFERENCES achievements(id) ON DELETE CASCADE,
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Performance Indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_lessons_language ON lessons(target_language);
CREATE INDEX IF NOT EXISTS idx_assessments_user ON assessments(user_id);
