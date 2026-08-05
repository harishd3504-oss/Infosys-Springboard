# Sahaayak - AI-Powered Literacy Learning Platform

**Sahaayak** is a modern, production-ready AI-first literacy platform designed specifically for neo-learners (adults, first-generation learners, and beginners). It provides personalized learning paths, real-time voice practice with speech-to-text evaluation, multilingual regional language support, adaptive assessments, gamified progress tracking, and an interactive AI tutor.

---

## 🏗️ Architecture Overview

Sahaayak follows a strict **Three-Tier Clean Architecture**:

```
                  ┌─────────────────────────────────────┐
                  │      React + Vite Frontend          │
                  │   (Tailwind, Framer Motion, Recharts)│
                  └──────────────────┬──────────────────┘
                                     │
                              REST API (JWT)
                                     │
                  ┌──────────────────▼──────────────────┐
                  │          FastAPI Backend            │
                  │     (Routing, Auth, Middleware)    │
                  └──────────────────┬──────────────────┘
                                     │
           ┌─────────────────────────┼─────────────────────────┐
           │                         │                         │
┌──────────▼──────────┐   ┌──────────▼──────────┐   ┌──────────▼──────────┐
│   SQLAlchemy ORM    │   │  Sarvam AI Service  │   │  Grok / Ollama LLM  │
│(PostgreSQL/SQLite)  │   │ (Speech STT/TTS)    │   │ (Tutor/Quizzes/Recs)│
└─────────────────────┘   └─────────────────────┘   └─────────────────────┘
```

> **Security Requirement**: The frontend **NEVER** communicates directly with the database or third-party AI providers. All requests flow through the FastAPI backend API.

---

## 🌟 Key Features

- **Mandatory First-Login Onboarding**: New users complete target language selection and a 6-stage placement check (Reading, Writing, Vocabulary, Listening, Speaking, Pronunciation).
- **Automated Level Placement**:
  - **Beginner (0-40)**: Alphabet -> Words -> Sentences -> Reading -> Conversation
  - **Intermediate (41-75)**: Grammar -> Vocabulary -> Listening -> Speaking
  - **Advanced (76-100)**: Conversation -> Writing -> Comprehension
- **Voice-Based Practice (Sarvam AI)**:
  - Audio recordings capped at 30 seconds.
  - Real-time speech-to-text transcription matching, accuracy, fluency, and pronunciation scoring.
- **Multilingual Support**: Supports 10 languages — English, Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Bengali, Punjabi.
- **AI Tutor & Recommendations**: Interactive tutor (powered by Grok, Ollama, or fallback engine) providing simple explanations in regional languages.
- **Gamification**: Duolingo-style XP rewards, daily streaks, level badges, and milestone achievements.
- **Resilient AI Fallback**: Automatic rule-based fallback engines guarantee 100% application stability even without active AI API keys.
- **Admin Panel**: RBAC management for user administration, publishing lessons, quiz creation, and platform analytics.

---

## 🛠️ Tech Stack

### Frontend
- **Framework**: React 18 + Vite
- **Styling**: Tailwind CSS (Claude-inspired minimal UI tokens, dark mode support)
- **Routing**: React Router DOM
- **HTTP Client**: Axios
- **State Management**: Context API
- **Animations & Icons**: Framer Motion, Lucide React
- **Charts**: Recharts

### Backend
- **Framework**: FastAPI (Python 3.10)
- **Database ORM**: SQLAlchemy 2.0
- **Validation**: Pydantic v2
- **Auth**: JWT Authentication (python-jose, bcrypt, Passlib)
- **Server**: Uvicorn

### Database & Deployment
- **Database**: PostgreSQL (with automatic SQLite fallback for local developer workflow)
- **DevOps**: Docker, Docker Compose, Nginx, GitHub Actions

---

## 📁 Project Structure

```
AI-Literacy-Platform/
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── components/    # Navbar, AudioRecorder, TutorWidget, StatCard, SkeletonLoader
│       ├── context/       # AuthContext, ThemeContext
│       ├── layouts/       # AppLayout
│       ├── pages/         # Landing, Login, Register, Onboarding, Assessment, Dashboard, etc.
│       ├── services/      # api.js
│       ├── App.jsx
│       └── main.jsx
├── backend/
│   ├── app/
│   │   ├── models/        # SQLAlchemy ORM Models
│   │   ├── schemas/       # Pydantic Schemas
│   │   ├── routes/        # Auth, Dashboard, Assessment, Lessons, Quiz, Voice, Progress, Admin
│   │   ├── services/      # Speech, Tutor, Recommendation, Quiz, Translation
│   │   ├── middleware/    # Auth middleware, Rate limiter
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── auth.py
│   │   └── main.py
│   ├── seed_data.py
│   └── requirements.txt
├── database/
│   └── init.sql           # PostgreSQL schema DDL
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── nginx.conf
├── .github/workflows/deploy.yml
└── README.md
```

---

## 🚀 Quickstart Guide

### 1. Backend Setup

```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt

# Run database auto-seeding & start FastAPI server
uvicorn app.main:app --reload --port 8000
```
- API Docs: `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```
- Frontend Application: `http://localhost:3000`

---

## 🐳 Docker Deployment

```bash
docker-compose up --build -d
```
- Nginx Reverse Proxy: `http://localhost:80`
- Backend API: `http://localhost:8000`

---

## 🔑 Demo Credentials

- **Admin User**: `admin@sahaayak.org` / `admin123`
- **Learner User**: Register any new account via `/register` to test the mandatory first-login onboarding flow.
