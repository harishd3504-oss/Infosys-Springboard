import express from 'express';
import { query } from '../db/index.js';
import { authenticateToken } from '../middleware/auth.js';

const router = express.Router();

const LANGUAGE_TTS_CODE = {
  English: 'en',
  Hindi: 'hi',
  Tamil: 'ta',
  Telugu: 'te',
  Kannada: 'kn',
  Malayalam: 'ml',
  Marathi: 'mr',
  Gujarati: 'gu',
  Bengali: 'bn',
  Punjabi: 'pa'
};

router.get('/tts', async (req, res) => {
  try {
    const text = req.query.text;
    const language = req.query.language || 'English';
    if (!text) {
      return res.status(400).json({ error: 'Text is required for TTS generation' });
    }
    const langCode = LANGUAGE_TTS_CODE[language] || 'en';
    const encoded = encodeURIComponent(text.slice(0, 300));
    const url = `https://translate.google.com/translate_tts?ie=UTF-8&q=${encoded}&tl=${langCode}&client=tw-ob`;

    const fetchRes = await fetch(url, {
      headers: { 'User-Agent': 'Mozilla/5.0' }
    });

    if (!fetchRes.ok) {
      return res.status(502).json({ error: 'TTS upstream error' });
    }

    const arrayBuffer = await fetchRes.arrayBuffer();
    const buffer = Buffer.from(arrayBuffer);

    res.setHeader('Content-Type', 'audio/mpeg');
    res.setHeader('Content-Disposition', `attachment; filename="sahaayak-voice-practice-${language.toLowerCase()}.mp3"`);
    res.setHeader('Cache-Control', 'public, max-age=86400');
    return res.send(buffer);
  } catch (err) {
    console.error('Error generating TTS:', err);
    res.status(500).json({ error: 'Failed to generate voice audio' });
  }
});

router.use(authenticateToken);

router.post('/', async (req, res) => {
  try {
    const { lesson_id, target_text, audio_base64, transcription } = req.body;
    const userId = req.user.id;

    if (!target_text) {
      return res.status(400).json({ error: 'target_text is required' });
    }

    const recognized = (transcription || '').trim();
    
    // Normalize text
    const normalize = (txt) => (txt || '').replace(/[’‘“”]/g, "'").replace(/[.,!?'"\-—;:()[\]{}।॥\n\r\t/\\#@$%^&*_+~`=<>|]/g, ' ').replace(/\s+/g, ' ').trim().toLowerCase();
    
    const normTarget = normalize(target_text);
    const normSpoken = normalize(recognized);
    
    let content_accuracy = 0;
    let pronunciation_score = 0;
    let fluency_score = 0;
    let overall_score = 0;
    let missing_words = [];
    let extra_words = [];

    if (!normSpoken) {
      overall_score = 0;
      content_accuracy = 0;
      pronunciation_score = 0;
      fluency_score = 0;
      missing_words = target_text.split(/\s+/).filter(Boolean);
    } else if (normTarget === normSpoken) {
      overall_score = 100;
      content_accuracy = 100;
      pronunciation_score = 100;
      fluency_score = 100;
      missing_words = [];
      extra_words = [];
    } else {
      const origTargetWords = target_text.split(/\s+/).filter(Boolean);
      const origSpokenWords = recognized.split(/\s+/).filter(Boolean);
      const targetWords = origTargetWords.map(w => normalize(w));
      const spokenWords = origSpokenWords.map(w => normalize(w));
      const m = targetWords.length;
      const n = spokenWords.length;

      // Longest Common Subsequence in word order
      const dpLCS = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0));
      for (let i = 1; i <= m; i++) {
        for (let j = 1; j <= n; j++) {
          if (targetWords[i - 1] === spokenWords[j - 1]) {
            dpLCS[i][j] = dpLCS[i - 1][j - 1] + 1;
          } else {
            dpLCS[i][j] = Math.max(dpLCS[i - 1][j], dpLCS[i][j - 1]);
          }
        }
      }
      const lcsCount = dpLCS[m][n];

      // Missing and extra words
      missing_words = origTargetWords.filter((tw, idx) => !spokenWords.includes(targetWords[idx]));
      extra_words = origSpokenWords.filter((sw, idx) => !targetWords.includes(spokenWords[idx]));

      const bagMatches = targetWords.filter(tw => spokenWords.includes(tw)).length;

      if (lcsCount === 0 && bagMatches === 0) {
        overall_score = 0;
        content_accuracy = 0;
        pronunciation_score = 0;
        fluency_score = 0;
        missing_words = origTargetWords;
        extra_words = origSpokenWords;
      } else {
        const orderRatio = bagMatches > 0 ? (lcsCount / bagMatches) : 0;
        const coverageRatio = bagMatches / Math.max(m, 1);
        const extraPenalty = Math.min(0.35, (extra_words.length / Math.max(m, 1)) * 0.20);
        const rawContent = Math.max(0, (coverageRatio * (0.3 + 0.7 * Math.pow(orderRatio, 1.5)) - extraPenalty)) * 100;
        
        content_accuracy = Math.round(Math.min(100, Math.max(0, rawContent)));
        if (content_accuracy < 10) {
          overall_score = 0;
          content_accuracy = 0;
          pronunciation_score = 0;
          fluency_score = 0;
        } else {
          pronunciation_score = Math.round(content_accuracy * 0.95);
          fluency_score = Math.round(content_accuracy * 0.90);
          overall_score = Math.round((content_accuracy * 0.5) + (pronunciation_score * 0.3) + (fluency_score * 0.2));
        }
      }
    }

    const accuracy_score = content_accuracy;

    let feedback = '';
    if (overall_score >= 85) {
      feedback = 'Excellent pronunciation! Your words are clear and fluent.';
    } else if (overall_score >= 40) {
      feedback = 'Good attempt! Try to practice the missing words and maintain consistent sequence.';
    } else {
      feedback = 'Keep practicing! Read the exact displayed sentence aloud clearly.';
    }

    // Record voice evaluation in database
    const recRes = await query(
      `INSERT INTO voice_recordings (user_id, lesson_id, target_text, transcribed_text, pronunciation_score, accuracy_score, fluency_score, overall_score, feedback)
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
       RETURNING id, lesson_id, target_text, transcribed_text, pronunciation_score, accuracy_score, fluency_score, overall_score, feedback`,
      [userId, lesson_id || null, target_text, recognized || 'Speech Detected', pronunciation_score, accuracy_score, fluency_score, overall_score, feedback]
    );

    // Award +15 XP to the user
    await query('UPDATE users SET xp = COALESCE(xp, 0) + 15 WHERE id = $1', [userId]);

    // Check achievement for voice practice accuracy >= 90%
    if (overall_score >= 90) {
      const achCheck = await query(
        "SELECT id FROM achievements WHERE user_id = $1 AND badge_name = 'Clear Voice'",
        [userId]
      );
      if (achCheck.rows.length === 0) {
        await query(
          `INSERT INTO achievements (user_id, badge_name, description, icon) 
           VALUES ($1, $2, $3, $4)`,
          [userId, 'Clear Voice', 'Achieved over 90% pronunciation accuracy!', '🎙️']
        );
      }
    }

    res.json(recRes.rows[0]);
  } catch (error) {
    console.error('Error in voice evaluation:', error);
    res.status(500).json({ error: 'Failed to process voice evaluation' });
  }
});

export default router;
