import os
import sqlite3
from flask import g
from configuration.config import Config


def get_db():
    """Return a per-request SQLite connection with Row factory enabled."""
    if "db" not in g:
        db_dir = os.path.dirname(Config.DATABASE_PATH)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        g.db = sqlite3.connect(Config.DATABASE_PATH, timeout=15.0)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    """Close the per-request SQLite connection."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Initialize SQLite schema and seed demo data if empty."""
    db_dir = os.path.dirname(Config.DATABASE_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(Config.DATABASE_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


def log_activity(student_id, activity_type, description):
    """Record a student activity event for the dashboard feed."""
    db = get_db()
    db.execute(
        "INSERT INTO activity_logs (student_id, activity_type, description) VALUES (?, ?, ?)",
        (student_id, activity_type, description),
    )
    db.commit()


def recalculate_readiness(student_id):
    """Compute and persist a realistic career readiness score (0-100) from DB records."""
    db = get_db()

    assessments = db.execute(
        "SELECT MAX(percentage) as best_pct FROM assessments WHERE student_id = ? GROUP BY skill_name",
        (student_id,),
    ).fetchall()
    avg_assessment = (
        sum(row["best_pct"] for row in assessments) / len(assessments)
        if assessments
        else 0
    )

    completed_projects = db.execute(
        "SELECT COUNT(*) as cnt FROM projects WHERE student_id = ? AND status = 'completed'",
        (student_id,),
    ).fetchone()["cnt"]

    roadmap = db.execute(
        "SELECT progress_percent FROM learning_roadmaps WHERE student_id = ? ORDER BY updated_at DESC LIMIT 1",
        (student_id,),
    ).fetchone()
    roadmap_pct = roadmap["progress_percent"] if roadmap else 0

    interviews = db.execute(
        "SELECT AVG(score) as avg_score FROM interview_results WHERE student_id = ?",
        (student_id,),
    ).fetchone()["avg_score"]
    interview_score = interviews if interviews else 0

    resume = db.execute(
        "SELECT summary, skills_text FROM resumes WHERE student_id = ?",
        (student_id,),
    ).fetchone()
    resume_bonus = 10 if (resume and resume["summary"] and resume["skills_text"]) else 0

    score = int(
        min(
            100,
            max(
                20,
                0.30 * avg_assessment
                + 0.25 * roadmap_pct
                + 0.20 * min(100, completed_projects * 33)
                + 0.15 * interview_score
                + resume_bonus,
            ),
        )
    )

    db.execute(
        "UPDATE profiles SET career_readiness_score = ?, updated_at = CURRENT_TIMESTAMP WHERE student_id = ?",
        (score, student_id),
    )
    db.commit()
    return score
