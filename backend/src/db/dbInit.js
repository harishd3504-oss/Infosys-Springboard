import { query } from './index.js';

export const initializeDb = async () => {
  try {
    console.log('Running database schema updates...');

    // 1. Update users table
    await query(`
      ALTER TABLE users 
      ADD COLUMN IF NOT EXISTS xp INT DEFAULT 0,
      ADD COLUMN IF NOT EXISTS streak_days INT DEFAULT 1,
      ADD COLUMN IF NOT EXISTS is_onboarded BOOLEAN DEFAULT FALSE,
      ADD COLUMN IF NOT EXISTS current_level VARCHAR(50) DEFAULT 'Beginner',
      ADD COLUMN IF NOT EXISTS preferred_language VARCHAR(50) DEFAULT 'English',
      ADD COLUMN IF NOT EXISTS learning_language VARCHAR(50) DEFAULT 'English',
      ADD COLUMN IF NOT EXISTS native_language VARCHAR(50) DEFAULT 'English',
      ADD COLUMN IF NOT EXISTS age INT DEFAULT 20,
      ADD COLUMN IF NOT EXISTS hashed_password VARCHAR(255),
      ADD COLUMN IF NOT EXISTS profile_photo VARCHAR(255);
    `);

    // 2. Update lessons table
    await query(`
      ALTER TABLE lessons 
      ADD COLUMN IF NOT EXISTS category VARCHAR(100) DEFAULT 'General',
      ADD COLUMN IF NOT EXISTS xp_reward INT DEFAULT 20,
      ADD COLUMN IF NOT EXISTS description TEXT,
      ADD COLUMN IF NOT EXISTS reading_material TEXT,
      ADD COLUMN IF NOT EXISTS examples JSONB DEFAULT '[]'::jsonb,
      ADD COLUMN IF NOT EXISTS vocabulary_cards JSONB DEFAULT '[]'::jsonb;
    `);

    // 3. Update achievements table
    await query(`
      ALTER TABLE achievements 
      ADD COLUMN IF NOT EXISTS icon VARCHAR(50) DEFAULT '🏆';
    `);

    // 4. Create quizzes table
    await query(`
      CREATE TABLE IF NOT EXISTS quizzes (
        id SERIAL PRIMARY KEY,
        lesson_id INT REFERENCES lessons(id) ON DELETE CASCADE,
        quiz_type VARCHAR(50) DEFAULT 'mcq',
        question TEXT NOT NULL,
        options JSONB NOT NULL,
        correct_answer VARCHAR(255) NOT NULL,
        explanation TEXT
      );
    `);

    // 5. Create quiz_attempts table
    await query(`
      CREATE TABLE IF NOT EXISTS quiz_attempts (
        id SERIAL PRIMARY KEY,
        user_id INT REFERENCES users(id) ON DELETE CASCADE,
        quiz_id INT REFERENCES quizzes(id) ON DELETE CASCADE,
        user_answer VARCHAR(255) NOT NULL,
        is_correct BOOLEAN NOT NULL,
        score DECIMAL(5,2) DEFAULT 0.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      );
    `);

    // 6. Create voice_recordings table
    await query(`
      CREATE TABLE IF NOT EXISTS voice_recordings (
        id SERIAL PRIMARY KEY,
        user_id INT REFERENCES users(id) ON DELETE CASCADE,
        lesson_id INT REFERENCES lessons(id) ON DELETE SET NULL,
        target_text TEXT NOT NULL,
        transcribed_text TEXT,
        pronunciation_score DECIMAL(5,2) DEFAULT 0.0,
        accuracy_score DECIMAL(5,2) DEFAULT 0.0,
        fluency_score DECIMAL(5,2) DEFAULT 0.0,
        overall_score DECIMAL(5,2) DEFAULT 0.0,
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      );
    `);

    console.log('Database tables verified and updated.');

    // Fix existing lessons with 'General' category — update to proper categories
    await query(`
      UPDATE lessons SET category = 'Alphabet' WHERE title ILIKE '%alphabet%' OR title ILIKE '%vowel%'
    `);
    await query(`
      UPDATE lessons SET category = 'Words' WHERE title ILIKE '%word%' OR title ILIKE '%greeting%' OR title ILIKE '%daily%'
    `);
    await query(`
      UPDATE lessons SET category = 'Sentences' WHERE title ILIKE '%sentence%'
    `);
    await query(`
      UPDATE lessons SET category = 'Reading' WHERE title ILIKE '%reading%' OR title ILIKE '%comprehension%' OR title ILIKE '%story%' OR title ILIKE '%golden%'
    `);
    await query(`
      UPDATE lessons SET category = 'Conversation' WHERE title ILIKE '%conversation%' OR title ILIKE '%shopping%' OR title ILIKE '%greeting%'
    `);
    await query(`
      UPDATE lessons SET category = 'Grammar' WHERE title ILIKE '%grammar%' OR title ILIKE '%verb%' OR title ILIKE '%noun%'
    `);
    await query(`
      UPDATE lessons SET category = 'Vocabulary' WHERE title ILIKE '%vocabulary%'
    `);

    // 7. Seed lessons and quizzes if empty
    const lessonCheck = await query('SELECT COUNT(*) FROM lessons');
    const lessonCount = parseInt(lessonCheck.rows[0].count, 10);

    if (lessonCount === 0) {
      console.log('Seeding lessons and quizzes...');

      const seededLessons = [
        {
          title: 'English Alphabets & Vowels',
          description: 'Learn the 26 letters of the English alphabet and core vowel sounds.',
          content: 'The English alphabet has 26 letters. The vowels are A, E, I, O, U.',
          difficulty_level: 'Beginner',
          language: 'English',
          category: 'Alphabet',
          xp_reward: 20,
          reading_material: 'The English alphabet has 26 letters. The vowels are A, E, I, O, U. All other letters are consonants.',
          examples: JSON.stringify([
            { text: 'A is for Apple', translation: 'ए से एप्पल (सेब)' },
            { text: 'B is for Book', translation: 'बी से बुक (किताब)' },
            { text: 'C is for Cat', translation: 'सी से कैट (बिल्ली)' }
          ]),
          vocabulary_cards: JSON.stringify([
            { word: 'Apple', translation: 'सेब', meaning: 'A sweet round fruit', example: 'I eat an apple daily.' },
            { word: 'Book', translation: 'किताब', meaning: 'Pages bound together to read', example: 'She is reading a book.' }
          ]),
          quizzes: [
            {
              question: 'Which of these is a vowel in English?',
              options: JSON.stringify(['B', 'E', 'C', 'D']),
              correct_answer: 'E',
              explanation: 'The vowels are A, E, I, O, U. All other letters are consonants.'
            }
          ]
        },
        {
          title: 'Common Daily Words',
          description: 'Master everyday vocabulary for greeting people, family, and home.',
          content: 'Greeting people respectfully is key to good communication. Use Hello, Thank you, and Welcome.',
          difficulty_level: 'Beginner',
          language: 'English',
          category: 'Words',
          xp_reward: 25,
          reading_material: 'Greeting people respectfully is key to good communication. Use Hello, Thank you, and Welcome to sound polite.',
          examples: JSON.stringify([
            { text: 'Hello, how are you?', translation: 'नमस्ते, आप कैसे हैं?' },
            { text: 'Thank you very much.', translation: 'आपका बहुत-बहुत धन्यवाद।' }
          ]),
          vocabulary_cards: JSON.stringify([
            { word: 'Hello', translation: 'नमस्ते', meaning: 'A friendly greeting', example: 'Hello, my name is Aarav.' },
            { word: 'Thank you', translation: 'धन्यवाद', meaning: 'Expression of gratitude', example: 'Thank you for your help.' }
          ]),
          quizzes: [
            {
              question: 'Which word is used to express gratitude or say thanks?',
              options: JSON.stringify(['Hello', 'Goodbye', 'Thank you', 'Please']),
              correct_answer: 'Thank you',
              explanation: 'Thank you is the standard phrase for expressing gratitude.'
            }
          ]
        },
        {
          title: 'Constructing Simple Sentences',
          description: 'Learn how to put Subject, Verb, and Object together clearly.',
          content: 'A simple sentence needs a subject (who) and an action verb (what they do).',
          difficulty_level: 'Beginner',
          language: 'English',
          category: 'Sentences',
          xp_reward: 20,
          reading_material: 'A simple sentence needs a subject (who) and an action verb (what they do). For example: "I read books."',
          examples: JSON.stringify([
            { text: 'I read books.', translation: 'मैं किताबें पढ़ता हूँ।' },
            { text: 'We drink water.', translation: 'हम पानी पीते हैं।' }
          ]),
          vocabulary_cards: JSON.stringify([
            { word: 'Read', translation: 'पढ़ना', meaning: 'To look at and understand written words', example: 'I read every night.' },
            { word: 'Water', translation: 'पानी', meaning: 'Liquid essential for life', example: 'Please give me some water.' }
          ]),
          quizzes: [
            {
              question: "Identify the action verb in the sentence: 'We drink water.'",
              options: JSON.stringify(['We', 'drink', 'water', 'none']),
              correct_answer: 'drink',
              explanation: "'drink' is the verb denoting the action in this sentence."
            }
          ]
        },
        {
          title: 'Reading Comprehension: The Golden Egg',
          description: 'Read the short story of the goose that laid golden eggs and understand the moral.',
          content: 'Read the story carefully: Once upon a time, a farmer had a goose that laid a golden egg every day.',
          difficulty_level: 'Intermediate',
          language: 'English',
          category: 'Reading',
          xp_reward: 30,
          reading_material: 'Once upon a time, a farmer had a goose that laid a golden egg every day. The farmer became rich, but grew greedy. He killed the goose to get all the gold at once, but found nothing inside.',
          examples: JSON.stringify([
            { text: 'The farmer had a goose.', translation: 'किसान के पास एक बत्तख थी।' },
            { text: 'He was greedy.', translation: 'वह लालची था।' }
          ]),
          vocabulary_cards: JSON.stringify([
            { word: 'Goose', translation: 'बत्तख', meaning: 'A large waterbird', example: 'The goose lives near the pond.' },
            { word: 'Greedy', translation: 'लालची', meaning: 'Wanting more than you need', example: 'Do not be greedy; share your food.' }
          ]),
          quizzes: [
            {
              question: 'Why did the farmer kill the goose?',
              options: JSON.stringify(['He wanted food', 'He was angry', 'He was greedy and wanted all gold at once', 'The goose was sick']),
              correct_answer: 'He was greedy and wanted all gold at once',
              explanation: 'The farmer killed the goose out of greed, hoping to get all golden eggs at once, but ended up losing everything.'
            }
          ]
        },
        {
          title: 'Basic Conversations: Shopping',
          description: 'Learn simple phrases used when buying goods in a shop.',
          content: 'Common phrases: How much is this? Do you have change? Can I buy this?',
          difficulty_level: 'Intermediate',
          language: 'English',
          category: 'Conversation',
          xp_reward: 35,
          reading_material: 'When shopping, you can ask "How much does this cost?" or say "I would like to buy this product, please."',
          examples: JSON.stringify([
            { text: 'How much is this book?', translation: 'यह किताब कितने की है?' },
            { text: 'I want to buy some apples.', translation: 'मैं कुछ सेब खरीदना चाहता हूँ।' }
          ]),
          vocabulary_cards: JSON.stringify([
            { word: 'Cost', translation: 'कीमत', meaning: 'Amount of money required to buy something', example: 'What is the cost of this pen?' },
            { word: 'Buy', translation: 'खरीदना', meaning: 'To get something by paying money', example: 'I want to buy a new shirt.' }
          ]),
          quizzes: [
            {
              question: 'Which question is correct to ask for the price of an item?',
              options: JSON.stringify(['Where is this?', 'Who are you?', 'How much is this?', 'Why is this here?']),
              correct_answer: 'How much is this?',
              explanation: '"How much is this?" is the standard question to ask for the price of an item.'
            }
          ]
        },
        {
          title: 'Grammar Basics: Verbs and Nouns',
          description: 'Learn the differences between naming words (nouns) and action words (verbs).',
          content: 'Nouns are names of places, persons, or things. Verbs are action words.',
          difficulty_level: 'Intermediate',
          language: 'English',
          category: 'Grammar',
          xp_reward: 30,
          reading_material: 'Nouns represent people, places, or things (e.g. John, London, table). Verbs represent actions (e.g. run, write, read).',
          examples: JSON.stringify([
            { text: 'Rohan (Noun) runs (Verb) fast.', translation: 'रोहन तेज दौड़ता है।' },
            { text: 'The teacher (Noun) writes (Verb) on the board.', translation: 'शिक्षक बोर्ड पर लिखते हैं।' }
          ]),
          vocabulary_cards: JSON.stringify([
            { word: 'Noun', translation: 'संज्ञा', meaning: 'Naming word', example: 'Delhi is a noun.' },
            { word: 'Verb', translation: 'क्रिया', meaning: 'Action word', example: 'Speak is a verb.' }
          ]),
          quizzes: [
            {
              question: "Identify the noun in this sentence: 'The baby cried.'",
              options: JSON.stringify(['The', 'baby', 'cried', 'none']),
              correct_answer: 'baby',
              explanation: "'baby' is the naming word (noun), while 'cried' is the verb."
            }
          ]
        }
      ];

      for (const les of seededLessons) {
        const insertRes = await query(`
          INSERT INTO lessons (title, content, difficulty_level, language, category, xp_reward, reading_material, examples, vocabulary_cards)
          VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
          RETURNING id
        `, [
          les.title,
          les.content,
          les.difficulty_level,
          les.language,
          les.category,
          les.xp_reward,
          les.reading_material,
          les.examples,
          les.vocabulary_cards
        ]);
        const lessonId = insertRes.rows[0].id;

        for (const q of les.quizzes) {
          await query(`
            INSERT INTO quizzes (lesson_id, question, options, correct_answer, explanation)
            VALUES ($1, $2, $3, $4, $5)
          `, [
            lessonId,
            q.question,
            q.options,
            q.correct_answer,
            q.explanation
          ]);
        }
      }

      console.log('Seeding completed successfully!');
    }
  } catch (error) {
    console.error('Error during database schema updates:', error);
  }
};
