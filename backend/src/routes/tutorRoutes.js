import express from 'express';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();
router.use(authenticateToken);

router.post('/', (req, res) => {
  const { message, lesson_id } = req.body;

  if (!message) {
    return res.status(400).json({ error: 'message is required' });
  }

  const queryText = message.toLowerCase().trim();
  let answer = '';
  let suggestions = ['Explain basic sentence rules', 'Give me a word example', 'How to practice pronunciation?'];

  const getGenerativeResponse = (query) => {
    if (query.includes('sentence') || query.includes('rule')) {
      return 'A simple sentence in English has a Subject (who or what) and a Verb (the action). For example: "The baby plays." or "I read books." Try writing a sentence with a subject and a verb!';
    } else if (query.includes('pronunciation') || query.includes('speak') || query.includes('sound')) {
      return 'To improve your pronunciation, try reading sentences slowly. Listen to the vowels (A, E, I, O, U) and repeat them. You can use the Voice Practice Lab to speak out loud and get instant feedback!';
    } else if (query.includes('example') || query.includes('word')) {
      return 'Here is a daily word: "Welcome" (Hindi: स्वागत). You can say: "Welcome to my house." (मेरे घर में आपका स्वागत है). It is used to greet people warmly!';
    } else if (query.includes('vowel') || query.includes('alphabet')) {
      return 'The English alphabet has 26 letters. There are 5 vowels: A, E, I, O, and U. Vowels are special because they help make word sounds (like "a" in "Apple" or "e" in "Book").';
    } else if (query.includes('how are you')) {
      return 'I am doing wonderfully! I am your AI Literacy Tutor, always here and ready to help you master reading, writing, and speaking. How can I assist you today?';
    } else if (query.includes('what is') || query.includes('who is') || query.includes('meaning')) {
      // Mocking definition lookup
      return `That is an excellent question! In the context of learning, understanding "${query.replace('what is', '').replace('meaning of', '').trim()}" is important. Usually, this refers to foundational concepts we cover in our vocabulary modules. Keep exploring words!`;
    } else if (query.includes('how to') || query.includes('can i')) {
      return `To achieve that, I recommend practicing consistently! Exploring our "Interactive Lessons Catalog" and completing 1 lesson every day will build your skills fast. Shall we start a lesson?`;
    } else {
      // Robust generative fallback for unprogrammed questions
      const cleaned = query.replace(/[?!]/g, '').trim();
      return `I understand you're asking about "${cleaned}". As an AI literacy tutor, I'm constantly learning! For now, the best way to master new topics is to read our interactive modules and practice speaking them out loud. Can I help you with a specific word or sentence structure?`;
    }
  };

  answer = getGenerativeResponse(queryText);

  res.json({
    answer,
    suggestions,
    source: 'Sahaayak AI Knowledge Engine'
  });
});

export default router;
