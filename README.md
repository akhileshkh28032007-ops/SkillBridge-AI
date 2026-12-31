# SkillBridge AI

**Tagline:** *Empowering Students for Tomorrow.*

SkillBridge AI is a full-stack, AI-powered student career development platform built with **Python Flask**, **SQLite**, **Chart.js**, **fpdf2**, and **Google Gemini API** integration. It helps students discover career opportunities, benchmark coding skills, follow personalized learning roadmaps, generate portfolio & hackathon projects, build ATS-ready PDF resumes, and practice technical/HR interviews.

---

## Key Features

1. **Modern Landing Page** — Animated particle canvas, platform overview, how-it-works guide, testimonials, pricing tiers, and Login / Get Started flows.
2. **Secure Authentication & Profiles** — Student registration, login/logout with `Werkzeug` salted password hashing, session management, and editable profile.
3. **Student Dashboard** — Live SQLite-backed KPIs (Career Readiness Score, Assessments, Completed Projects, Roadmap Progress), Chart.js Radar & Bar charts, recommended tasks, and recent activity feed.
4. **AI Career Guidance** — Personalized career role recommendations, match scores, required skills, localized salary ranges, and next learning steps.
5. **Interactive Skill Assessments** — 10-question MCQ quizzes for **Python, C, Java, HTML, CSS, and JavaScript** with instant grading, explanations, skill-level detection (`Beginner`, `Intermediate`, `Advanced`), and history tracking.
6. **Personalized Learning Roadmap** — Beginner/Intermediate/Advanced tracks with daily goals, weekly milestones, course recommendations, and interactive task checkboxes.
7. **AI Project Generator** — Generates capstone and 24–48h Hackathon project blueprints with tech stacks and implementation roadmaps; supports saving and marking projects Completed.
8. **AI Resume Builder & PDF Export** — Live resume preview and one-click ATS-friendly PDF download powered by `fpdf2`.
9. **Interview Preparation** — Technical questions, HR (STAR) questions, MCQ practice, and AI Mock Interview evaluation with scoring and feedback.
10. **AI Personal Assistant** — Floating context-aware chatbot persisted in SQLite (`chat_history`), powered by Gemini API with graceful offline/missing-key fallback.

---

## Project Structure

```text
SkillBridge-AI/
├── app.py                     # Flask application factory & entry point
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── .gitignore
├── README.md
├── configuration/
│   ├── __init__.py
│   └── config.py              # App & Gemini configuration
├── database/
│   ├── __init__.py
│   ├── db.py                  # SQLite connection, readiness score & activity helpers
│   ├── schema.sql             # 10 relational SQLite tables
│   └── seed.py                # Automatic demo student account seeder
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py         # Register, login, logout, profile
│   ├── main_routes.py         # Page routes (landing, dashboard, all modules)
│   └── api_routes.py          # JSON APIs, quiz grading, PDF export, AI endpoints
├── services/
│   ├── __init__.py
│   ├── gemini_service.py      # Gemini REST integration + intelligent fallback
│   ├── pdf_service.py         # ATS PDF resume generator (fpdf2)
│   ├── quiz_data.py           # 60 skill assessment questions (6 languages)
│   └── interview_data.py      # Technical, HR & MCQ interview banks
├── static/
│   ├── css/style.css          # Dark navy glassmorphism theme
│   ├── js/
│   │   ├── main.js            # UI helpers, toasts, mobile drawer
│   │   ├── charts.js          # Chart.js Radar & Bar visualizations
│   │   └── chatbot.js         # Floating AI assistant logic
│   └── images/logo.svg
└── templates/                 # Jinja2 HTML templates
```

---

## Local Setup Instructions

### 1. Clone or Open the Project
Open the `SkillBridge-AI` folder in VS Code or a terminal.

### 2. Create & Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (Optional for Gemini AI)
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Edit `.env` and add your `GEMINI_API_KEY` (get one from [Google AI Studio](https://aistudio.google.com/apikey)) and a `SECRET_KEY`.
> **Note:** If `GEMINI_API_KEY` is omitted or invalid, SkillBridge AI gracefully falls back to built-in intelligent responses so every feature continues to work out of the box. Never place API keys in frontend JavaScript.

### 5. Run the Application
```bash
python app.py
```
Open your browser and visit: **http://127.0.0.1:5000**

---

## Demo Student Account
A demo account is automatically seeded on first launch:
- **Email:** `demo@skillbridge.ai`
- **Password:** `Demo@1234`

You can also click **Auto-Fill Demo Credentials** on the Login page or register a brand-new student account.

---

## Deploying to Render (Production)

The repository includes [render.yaml](render.yaml) and [Procfile](Procfile) for one-click Render deployment with **Gunicorn**:
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`
- **Environment Variables:**
  - `FLASK_ENV=production`
  - `FLASK_DEBUG=False`
  - `SECRET_KEY` (auto-generated by Render or set a strong 32+ char secret)
  - `GEMINI_API_KEY` (optional, kept strictly server-side)

