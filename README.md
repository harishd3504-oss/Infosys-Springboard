# AI-Powered Literacy Assistant for Neo-Learners

## Milestone 1 + Milestone 2

This repository contains the completed development work for **Milestone 1 and Milestone 2** of the **AI-Powered Literacy Assistant for Neo-Learners**.

The project is designed to provide a complete digital literacy learning platform for neo-learners. It combines authentication, learner assessment, personalized dashboards, learning paths, lessons, voice-based learning and practice, progress tracking, recommendations, and AI-powered speech analysis.

---

# 📌 Project Overview

The **AI-Powered Literacy Assistant for Neo-Learners** is a full-stack web application that helps learners improve their literacy skills through personalized assessments, learning content, voice-based practice, progress tracking, and recommendations.

The application provides:

- User registration and authentication
- Secure login using JWT
- Learner onboarding
- Literacy assessment
- Automatic assessment evaluation
- Result and proficiency calculation
- Personalized learner dashboard
- Learning path generation
- Lesson-based learning
- Voice learning
- Voice practice
- Speech analysis
- Progress tracking
- Personalized recommendations
- Admin panel
- Multi-language support
- PostgreSQL database integration
- REST API backend

---

# 🚀 Milestone 1

## Milestone 1 Objective

Milestone 1 focuses on building the **core foundation of the literacy assistant**, including authentication, learner profiles, assessment, results, dashboard tracking, and PostgreSQL database integration.

## Milestone 1 Features

### 1. User Registration

Learners can create an account by providing:

- Name
- Email
- Password
- Age
- Preferred language

Passwords are securely hashed before being stored in the database.

### 2. User Login

Registered users can log in using their email and password.

After successful authentication:

- JWT authentication is generated
- User session is maintained
- The learner is redirected to the dashboard

### 3. Learner Profile

The application maintains learner information including:

- Name
- Email
- Age
- Preferred language
- Learning progress
- Assessment history
- Proficiency level

### 4. Literacy Assessment

Learners can take a literacy assessment containing multiple-choice questions.

The assessment supports:

- Multiple questions
- Question navigation
- Next button
- Previous button
- Answer selection
- Assessment submission
- Automatic score calculation

### 5. Assessment Evaluation

The backend automatically calculates:

- Total questions
- Correct answers
- Incorrect answers
- Score
- Percentage
- Proficiency level

Example proficiency levels include:

- Beginner
- Elementary
- Intermediate
- Advanced

### 6. Result Page

After completing the assessment, the learner is redirected to the result page.

The result page displays:

- Total score
- Correct answers
- Incorrect answers
- Percentage
- Proficiency level

### 7. Dashboard

The learner dashboard provides a personalized overview of learning progress.

The dashboard displays:

- Welcome message
- Total assessments
- Latest assessment score
- Percentage
- Current proficiency level
- Learning progress
- Recommended learning activities

### 8. PostgreSQL Database

Milestone 1 uses PostgreSQL for persistent data storage.

The database stores:

- User information
- Authentication data
- Assessment questions
- Assessment attempts
- Assessment results
- Learner progress
- Learning information

---

# 🚀 Milestone 2

## Milestone 2 Objective

Milestone 2 extends the core literacy assistant into a more complete **AI-powered personalized learning platform**.

It builds on Milestone 1 by introducing personalized learning paths, lessons, voice-based learning, voice practice, speech analysis, progress tracking, recommendations, multilingual support, and administrative functionality.

## Milestone 2 Features

### 1. Learner Onboarding

The onboarding system collects learner preferences and information to personalize the learning experience.

The onboarding process can include:

- Learner information
- Preferred language
- Learning preferences
- Literacy goals
- Skill level
- Learning interests

### 2. Personalized Learning Path

The system provides a learning path based on the learner's:

- Assessment performance
- Proficiency level
- Learning progress
- Preferred language
- Learning goals

The learning path contains structured learning activities.

### 3. Lessons

Learners can access lessons designed according to their literacy level.

Lessons can contain:

- Reading material
- Vocabulary
- Grammar activities
- Practice exercises
- Learning activities
- Progress tracking

### 4. Voice Learning

The Voice Learning module allows learners to improve literacy through voice-based activities.

Learners can:

- Listen to learning content
- Practice pronunciation
- Read sentences aloud
- Interact with voice-based learning activities
- Receive speech-related feedback

### 5. Voice Practice

The Voice Practice module provides dedicated speaking and reading practice.

The learner can:

- Start a voice practice session
- Record speech
- Submit the recording for analysis
- Receive feedback
- Review performance

### 6. Speech Analysis

The system includes speech analysis functionality to evaluate learner voice input.

Speech analysis can provide feedback related to:

- Pronunciation
- Speaking performance
- Speech clarity
- Reading performance
- Detected errors
- Improvement areas

### 7. Progress Tracking

The platform tracks learner progress across different learning activities.

Progress information can include:

- Completed lessons
- Assessment scores
- Voice practice attempts
- Learning path completion
- Skill improvement
- Overall progress

### 8. Recommendations

The recommendation module provides personalized learning suggestions.

Recommendations can be generated using:

- Assessment results
- Proficiency level
- Learning progress
- Completed lessons
- Voice practice performance
- Learner preferences

Examples include:

- Recommended lessons
- Recommended practice activities
- Vocabulary exercises
- Reading activities
- Voice practice activities

### 9. Multi-Language Support

The application supports multiple languages through the translation and language context system.

The interface can adapt according to the learner's preferred language.

The project includes language management through:

- Language Context
- Translation files
- Dynamic UI text
- Preferred language settings

### 10. Admin Panel

The project includes an administrative interface for managing and monitoring the learning platform.

The admin functionality can provide access to:

- Learner information
- Learning activities
- Assessment information
- Progress information
- Platform management

---

# 🏗️ System Architecture

The project follows a **full-stack three-layer architecture**.

```text
                    ┌──────────────────────────────┐
                    │          Learner             │
                    │      Web Browser / UI        │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │       React Frontend         │
                    │                              │
                    │  Pages                       │
                    │  Components                  │
                    │  Context                     │
                    │  Routing                     │
                    │  API Services                │
                    │  Tailwind CSS                │
                    └──────────────┬───────────────┘
                                   │
                              REST API
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │      Backend API             │
                    │                              │
                    │  Node.js / Express           │
                    │  Authentication              │
                    │  JWT Middleware              │
                    │  Controllers                  │
                    │  Services                     │
                    │  Speech Analysis              │
                    └──────────────┬───────────────┘
                                   │
                              SQL / Queries
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │       PostgreSQL             │
                    │                              │
                    │  Users                        │
                    │  Assessments                 │
                    │  Results                     │
                    │  Progress                    │
                    │  Lessons                     │
                    │  Learning Paths               │
                    └──────────────────────────────┘
