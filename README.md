# AI-Powered Literacy Assistant for Neo-Learners (Milestone 1)

This repository contains the foundational Milestone 1 release of the AI-Powered Literacy Assistant. It implements authentication, a learner profile, dashboard tracking, and a full literacy assessment system connected to a PostgreSQL database.

## Project Structure
- `frontend/`: React + Vite frontend application styled with Tailwind CSS. Contains pages, routing, state management (Context), and API services.
- `backend/`: Node.js + Express backend providing a REST API. Contains controllers for authentication and assessments, along with JWT middleware and database connections.
- `database/`: SQL scripts for schema creation and seed data insertion.

## Prerequisites
- **Node.js**: v18 or later
- **npm**: v9 or later
- **PostgreSQL**: v14 or later

## 1. Database Setup

1. Open your PostgreSQL terminal (e.g. `psql -U postgres`) and create the database:
   ```sql
   CREATE DATABASE literacy_assistant;
   \c literacy_assistant;
   ```
2. Run the provided SQL scripts from the root of this project:
   ```bash
   psql -U postgres -d literacy_assistant -f database/schema.sql
   psql -U postgres -d literacy_assistant -f database/seed.sql
   ```

## 2. Backend Setup

1. Open a terminal and navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Create a `.env` file (you can copy `.env.example`):
   ```bash
   cp .env.example .env
   ```
   *Make sure `DATABASE_URL` matches your local PostgreSQL credentials.*
4. Start the backend development server:
   ```bash
   npm run dev
   ```
   The backend will run at `http://localhost:5000`.

## 3. Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the frontend development server:
   ```bash
   npm run dev
   ```
   The frontend will run at `http://localhost:5173`.

---

## Testing the Flow

### 1. Registration
- Navigate to the frontend (e.g., `http://localhost:5173/register`).
- Enter a name, email, password, age, and preferred language.
- Upon successful registration, you will be redirected to the Login page. 
- Passwords are securely hashed with `bcrypt` in the PostgreSQL database.

### 2. Login
- On the Login page (`http://localhost:5173/login`), enter your newly created credentials.
- After a successful login, a JWT is generated and stored locally, redirecting you to the Dashboard.

### 3. Dashboard
- Upon logging in, you'll see a personalized welcome message pulled from the database.
- The dashboard displays your total assessments taken, latest score, and proficiency level. (It will be empty on your first login).

### 4. Taking an Assessment
- Click "Take Assessment" on the dashboard.
- You will be presented with a 10-question MCQ test seeded from the database.
- Navigate through questions using "Next" and "Previous". 
- Click "Submit Assessment" at the end. Your score, percentage, and proficiency level will be calculated by the backend and stored in PostgreSQL.

### 5. Viewing Results
- After submission, you will be redirected to the Result page.
- It displays your score, correct/incorrect answer counts, and calculated proficiency level (e.g., "Intermediate").
- Click "Go to Dashboard" to verify that your dashboard progress card has been automatically updated with this new attempt!
