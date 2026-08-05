import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to inject stored JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('sahaayak_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => Promise.reject(error));

// Interceptor for 401 unauthenticated redirect
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('sahaayak_token');
      localStorage.removeItem('sahaayak_user');
      if (window.location.pathname !== '/login' && window.location.pathname !== '/register' && window.location.pathname !== '/') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const authService = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  updateLanguage: (language) => api.post('/auth/update-language', { learning_language: language }),
};

export const assessmentService = {
  submitAssessment: (data) => api.post('/assessment', data),
  getLatestAssessment: () => api.get('/assessment'),
};

export const learningPathService = {
  getLearningPath: () => api.get('/learning-path'),
};

export const lessonService = {
  getLessons: (category, level) => api.get('/lessons', { params: { category, level } }),
  getLessonDetail: (id) => api.get(`/lessons/${id}`),
  completeLesson: (id) => api.post(`/lessons/${id}/complete`),
};

export const quizService = {
  submitAnswer: (quizId, userAnswer) => api.post('/quiz', { quiz_id: quizId, user_answer: userAnswer }),
};

export const voiceService = {
  evaluateVoice: (lessonId, targetText, audioBase64, transcription) => api.post('/voice', {
    lesson_id: lessonId,
    target_text: targetText,
    audio_base64: audioBase64,
    transcription: transcription
  }),
};

export const progressService = {
  getProgress: () => api.get('/progress'),
  getDashboard: () => api.get('/dashboard'),
  getRecommendations: () => api.get('/recommendations'),
};

export const tutorService = {
  askTutor: (query, lessonId = null) => api.post('/tutor/ask', { query, context_lesson_id: lessonId }),
};

export const adminService = {
  getStats: () => api.get('/admin/stats'),
  getUsers: () => api.get('/admin/users'),
  createLesson: (data) => api.post('/admin/lessons', data),
  getAnalytics: () => api.get('/admin/analytics'),
};

export default api;
