import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth service
export const authService = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  register: (userData) => api.post('/auth/register', userData),
  getProfile: () => api.get('/auth/profile'),
  updateLanguage: (language) => api.post('/auth/update-language', { language }),
  updateLevel: (level) => api.post('/auth/update-level', { level }),
  markOnboarded: (level) => api.post('/auth/mark-onboarded', { level }),
  uploadPhoto: (fileOrData) => {
    if (typeof fileOrData === 'string') {
      return api.post('/auth/upload-photo', { photo_data: fileOrData });
    }
    const formData = new FormData();
    formData.append('file', fileOrData);
    return api.post('/auth/upload-photo', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  }
};

// Progress / Dashboard service
export const progressService = {
  getDashboard: (language) => api.get('/dashboard', { params: language ? { language } : {} }),
  getProgress: () => api.get('/progress'),
};

// Reports service
export const reportService = {
  getReports: () => api.get('/reports'),
};

// Assessment service
export const assessmentService = {
  getAssessments: () => api.get('/assessment'),
  getAssessmentById: (id) => api.get(`/assessment/${id}`),
  submitAssessment: (data) => api.post('/assessment', data),
  evaluateOnboarding: (payload) => api.post('/assessment', payload),
};

// Lesson service
export const lessonService = {
  getLessons: (category, language) =>
    api.get('/lessons', {
      params: {
        ...(category && category !== 'All' ? { category } : {}),
        ...(language ? { language } : {}),
      },
    }),
  getLessonById: (id) => api.get(`/lessons/${id}`),
  getRecommendations: (language) =>
    api.get('/lessons/recommendations', { params: language ? { language } : {} }),
  submitAttempt: (lessonId, answers, timeTaken = 0) =>
    api.post(`/lessons/${lessonId}/attempt`, { answers, time_taken_seconds: timeTaken }),
  completeLesson: (id, score = 100.0) => api.post(`/lessons/${id}/complete`, { score }),
};

// Learning path service
export const learningPathService = {
  getLearningPath: () => api.get('/learning-path'),
};

// Learning Plan service
export const learningPlanService = {
  getPlan: () => api.get('/learning-plans'),
  addItem: (title, category = 'General', lessonId = null) =>
    api.post('/learning-plans/items', { title, category, lesson_id: lessonId }),
  updateItemStatus: (itemId, status) =>
    api.patch(`/learning-plans/items/${itemId}`, { status }),
};

// Official Learning Resources
export const officialLearningService = {
  getResources: (params) => api.get('/official-learning', { params }),
  getResourceById: (id) => api.get(`/official-learning/${id}`),
};

// Notification service
export const notificationService = {
  getNotifications: () => api.get('/notifications'),
  getUnreadCount: () => api.get('/notifications/unread-count'),
  markRead: (id) => api.patch(`/notifications/${id}/read`),
  markAllRead: () => api.patch('/notifications/read-all'),
};

// Quiz service
export const quizService = {
  submitQuiz: (quiz_id, user_answer) => api.post('/quiz', { quiz_id, user_answer }),
};

// Voice service
export const voiceService = {
  evaluateVoice: (lessonId, targetText, audioBase64, transcription) =>
    api.post('/voice', {
      lesson_id: lessonId,
      target_text: targetText,
      audio_base64: audioBase64,
      transcription,
    }),
};

// AI Tutor service
export const tutorService = {
  askTutor: (message, lessonId = null) => api.post('/tutor', { message, lesson_id: lessonId }),
  chat: (message, conversationId = null, lessonId = null) =>
    api.post('/tutor/chat', { message, conversation_id: conversationId, lesson_id: lessonId }),
  getConversations: () => api.get('/tutor/conversations'),
  getConversationMessages: (id) => api.get(`/tutor/conversations/${id}/messages`),
};

// Admin service
export const adminService = {
  getStats: () => api.get('/admin/stats'),
  getUsers: () => api.get('/admin/users'),
  getAnalytics: () => api.get('/admin/analytics'),
  createLesson: (lessonData) => api.post('/admin/lessons', lessonData),
};

export default api;
