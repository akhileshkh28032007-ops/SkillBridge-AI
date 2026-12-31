import json
import sqlite3
from werkzeug.security import generate_password_hash
from configuration.config import Config


def seed_demo_data():
    """Insert a rich demo student account if no students exist yet."""
    conn = sqlite3.connect(Config.DATABASE_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    existing = conn.execute("SELECT COUNT(*) as cnt FROM students").fetchone()["cnt"]
    if existing > 0:
        conn.close()
        return

    password_hash = generate_password_hash("Demo@1234")
    try:
        cur = conn.execute(
            "INSERT INTO students (full_name, email, password_hash) VALUES (?, ?, ?)",
            ("Aarav Sharma", "demo@skillbridge.ai", password_hash),
        )
    except sqlite3.IntegrityError:
        conn.close()
        return
    student_id = cur.lastrowid

    conn.execute(
        """
        INSERT INTO profiles (
            student_id, university, degree, graduation_year, location,
            bio, interests, skills, target_role, career_readiness_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_id,
            "National Institute of Technology",
            "B.Tech in Computer Science & Engineering",
            "2027",
            "Bengaluru, India",
            "Passionate CS undergraduate building full-stack web apps and exploring applied AI.",
            "Artificial Intelligence, Full-Stack Development, Cloud Architecture",
            "Python, JavaScript, HTML, CSS, SQL, Flask, Git",
            "AI & Full-Stack Engineer",
            76,
        ),
    )

    # Sample Assessments
    sample_assessments = [
        ("Python", 8, 10, 80, "Advanced"),
        ("JavaScript", 7, 10, 70, "Intermediate"),
        ("HTML", 9, 10, 90, "Advanced"),
        ("CSS", 8, 10, 80, "Advanced"),
        ("Java", 6, 10, 60, "Intermediate"),
    ]
    for skill, score, total, pct, level in sample_assessments:
        conn.execute(
            """
            INSERT INTO assessments (student_id, skill_name, score, total_questions, percentage, skill_level)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (student_id, skill, score, total, pct, level),
        )

    # Sample Learning Roadmap
    weeks = [
        {
            "week": 1,
            "title": "Python & Backend Foundations",
            "tasks": [
                {"id": "w1t1", "title": "Master Python data structures & OOP", "done": True},
                {"id": "w1t2", "title": "Build REST APIs with Flask & SQLite", "done": True},
                {"id": "w1t3", "title": "Implement JWT/Session authentication", "done": True},
            ],
            "course": "CS50's Web Programming with Python & JavaScript",
        },
        {
            "week": 2,
            "title": "Modern Frontend & Interactive UI",
            "tasks": [
                {"id": "w2t1", "title": "Responsive CSS Grid, Flexbox & Glassmorphism", "done": True},
                {"id": "w2t2", "title": "Async JavaScript (Fetch API & DOM state)", "done": True},
                {"id": "w2t3", "title": "Data visualization with Chart.js", "done": False},
            ],
            "course": "Frontend Masters: Modern JavaScript & UI Architecture",
        },
        {
            "week": 3,
            "title": "Generative AI & System Design",
            "tasks": [
                {"id": "w3t1", "title": "Prompt engineering & Gemini API integration", "done": False},
                {"id": "w3t2", "title": "Deploy full-stack AI app to cloud", "done": False},
                {"id": "w3t3", "title": "Complete 2 mock technical interviews", "done": False},
            ],
            "course": "DeepLearning.AI: Building Systems with LLM APIs",
        },
    ]
    conn.execute(
        """
        INSERT INTO learning_roadmaps (student_id, title, level, target_role, daily_goal, weeks_json, progress_percent)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_id,
            "AI & Full-Stack Engineer Track",
            "Intermediate",
            "AI & Full-Stack Engineer",
            "2 hours/day — 1 coding module + 30 min DSA",
            json.dumps(weeks),
            56,
        ),
    )

    # Sample Projects
    sample_projects = [
        (
            "SmartCampus AI — Student Doubts & Notes Assistant",
            "EdTech & AI",
            "Intermediate",
            "An AI-powered study companion that summarizes lecture notes, generates flashcards, and answers syllabus questions using Gemini.",
            json.dumps(["Python", "Flask", "SQLite", "Gemini API", "JavaScript"]),
            json.dumps([
                "Design SQLite schema for notes and flashcard decks",
                "Build Flask upload & text extraction endpoints",
                "Integrate Gemini API for summarization and Q&A",
                "Create responsive glassmorphic study dashboard",
            ]),
            1,
            "completed",
        ),
        (
            "DevPulse — Real-Time GitHub & Portfolio Tracker",
            "Developer Tools",
            "Beginner",
            "A clean analytics dashboard that tracks coding streaks, repository metrics, and skill growth over time.",
            json.dumps(["HTML", "CSS", "JavaScript", "Chart.js", "Python"]),
            json.dumps([
                "Set up REST API to fetch repository metadata",
                "Store weekly snapshots in SQLite",
                "Render interactive Chart.js commit & language charts",
            ]),
            0,
            "completed",
        ),
        (
            "FinGuard — Student Expense & Scholarship Matcher",
            "FinTech",
            "Advanced",
            "Predicts monthly student spending patterns and matches students with relevant scholarships using AI.",
            json.dumps(["Python", "Flask", "Chart.js", "Gemini API", "SQLite"]),
            json.dumps([
                "Build expense categorization pipeline",
                "Create scholarship matching prompt workflow",
                "Add budget alerts and exportable reports",
            ]),
            1,
            "in_progress",
        ),
    ]
    for title, cat, diff, desc, techs, roadmap, is_hack, status in sample_projects:
        conn.execute(
            """
            INSERT INTO projects (student_id, title, category, difficulty, description, technologies_json, roadmap_json, is_hackathon, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (student_id, title, cat, diff, desc, techs, roadmap, is_hack, status),
        )

    # Sample Resume
    conn.execute(
        """
        INSERT INTO resumes (
            student_id, full_name, email, phone, location, linkedin, github,
            summary, education_json, skills_text, projects_json, experience_json, certifications_text
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_id,
            "Aarav Sharma",
            "demo@skillbridge.ai",
            "+91 98765 43210",
            "Bengaluru, India",
            "linkedin.com/in/aarav-sharma-dev",
            "github.com/aarav-sharma",
            "Computer Science undergraduate with strong foundations in Python, Flask, JavaScript, and applied Generative AI. Experienced in building end-to-end web applications and hackathon prototypes.",
            json.dumps([
                {
                    "institution": "National Institute of Technology",
                    "degree": "B.Tech in Computer Science & Engineering",
                    "year": "2023 - 2027",
                    "gpa": "8.9 / 10.0",
                }
            ]),
            "Python, JavaScript, HTML5, CSS3, Flask, SQLite, Java, C, Git, Chart.js, Gemini API",
            json.dumps([
                {
                    "name": "SmartCampus AI",
                    "tech": "Python, Flask, Gemini API, SQLite",
                    "highlights": "Built an AI study assistant serving 150+ peers during campus hackathon; reduced revision prep time by 40%.",
                },
                {
                    "name": "DevPulse Portfolio Tracker",
                    "tech": "JavaScript, Chart.js, Flask",
                    "highlights": "Designed interactive analytics dashboard tracking coding streaks and language proficiency.",
                },
            ]),
            json.dumps([
                {
                    "role": "Software Engineering Intern",
                    "company": "CloudNova Labs",
                    "duration": "May 2025 - Jul 2025",
                    "highlights": "Developed RESTful microservices in Flask and automated SQLite/PostgreSQL data validation scripts.",
                }
            ]),
            "Google Cloud Digital Leader • Meta Front-End Developer Certificate • Smart India Hackathon Finalist",
        ),
    )

    # Sample Interview Results
    conn.execute(
        """
        INSERT INTO interview_results (student_id, interview_type, topic, question, user_answer, ai_feedback, score)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_id,
            "Mock",
            "Python & Backend",
            "Explain how Flask handles application context and database connections per request.",
            "Flask uses the `g` object tied to the application context so each request gets a fresh connection, which is closed in teardown_appcontext.",
            "Strong, accurate explanation! Mentioning `teardown_appcontext` and thread-local/contextvar isolation shows solid production awareness.",
            85,
        ),
    )

    # Sample Activity Logs
    activities = [
        ("assessment", "Scored 90% (Advanced) in HTML Skill Assessment"),
        ("project", "Completed project: SmartCampus AI — Student Doubts & Notes Assistant"),
        ("interview", "Completed Mock Interview on Python & Backend (Score: 85/100)"),
        ("roadmap", "Updated Intermediate AI & Full-Stack Engineer Roadmap (56% complete)"),
    ]
    for act_type, desc in activities:
        conn.execute(
            "INSERT INTO activity_logs (student_id, activity_type, description) VALUES (?, ?, ?)",
            (student_id, act_type, desc),
        )

    conn.commit()
    conn.close()
