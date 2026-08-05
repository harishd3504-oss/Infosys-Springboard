# Git Workflow & Branching Guidelines

As outlined in today's lesson specification, developers working on **BhashaVibe / AI-Literacy-Platform** must follow a strict Git workflow to avoid direct commits to `main`.

---

## 1. Clone Repository
```bash
git clone <repository-url>
cd AI-Literacy-Platform
```

---

## 2. Branch Naming Convention
Create feature branches off `main` before starting any work:
```bash
# For new features
git checkout -b feature/sarvam-voice-studio

# For bug fixes
git checkout -b fix/jwt-token-expiration

# For documentation or seed data
git checkout -b docs/curriculum-hindi
```

---

## 3. Recommended Project Structure
Never mix frontend, backend, or database directly.
```
AI-Literacy-Platform/
├── frontend/             # Single Page Application
├── backend/              # FastAPI REST API & Sarvam AI Service
└── database/             # SQLAlchemy DB Models & SQLite/PostgreSQL
```

> **Rule**: The Frontend must **NEVER** connect to the database directly. All data access must pass through protected FastAPI REST API routes verified by JWT tokens.

---

## 4. Development & Commit Workflow

```bash
# Stage changed files
git add .

# Commit with a descriptive conventional message
git commit -m "feat(voice): integrate Sarvam AI speech analysis and audio visualizer canvas"

# Push to your feature branch
git push origin feature/sarvam-voice-studio
```

---

## 5. Pull Request & Merge
1. Open a Pull Request (PR) against `main`.
2. Ensure automated backend tests and seed validation pass.
3. Obtain team review before merging into `main`.
