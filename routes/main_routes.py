import json
from flask import Blueprint, render_template, session
from database.db import get_db
from routes.auth_routes import login_required
from services.quiz_data import QUIZ_BANK
from services.interview_data import TECHNICAL_QUESTIONS, HR_QUESTIONS, INTERVIEW_MCQS

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def landing():
    return render_template("landing.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    student_id = session["student_id"]
    db = get_db()

    student = db.execute("SELECT id, full_name, email FROM students WHERE id = ?", (student_id,)).fetchone()
    profile = db.execute("SELECT * FROM profiles WHERE student_id = ?", (student_id,)).fetchone()

    assessments = db.execute(
        "SELECT skill_name, MAX(percentage) as best_pct, skill_level, MAX(created_at) as latest "
        "FROM assessments WHERE student_id = ? GROUP BY skill_name ORDER BY best_pct DESC",
        (student_id,),
    ).fetchall()

    total_assessments = db.execute(
        "SELECT COUNT(*) as cnt FROM assessments WHERE student_id = ?", (student_id,)
    ).fetchone()["cnt"]

    completed_projects = db.execute(
        "SELECT COUNT(*) as cnt FROM projects WHERE student_id = ? AND status = 'completed'",
        (student_id,),
    ).fetchone()["cnt"]

    total_projects = db.execute(
        "SELECT COUNT(*) as cnt FROM projects WHERE student_id = ?", (student_id,)
    ).fetchone()["cnt"]

    roadmap = db.execute(
        "SELECT * FROM learning_roadmaps WHERE student_id = ? ORDER BY updated_at DESC LIMIT 1",
        (student_id,),
    ).fetchone()

    recommended_tasks = []
    roadmap_progress = 0
    if roadmap:
        roadmap_progress = roadmap["progress_percent"]
        weeks = json.loads(roadmap["weeks_json"])
        for w in weeks:
            for t in w.get("tasks", []):
                if not t.get("done"):
                    recommended_tasks.append({"week": w["week"], "title": t["title"]})

    activities = db.execute(
        "SELECT activity_type, description, created_at FROM activity_logs "
        "WHERE student_id = ? ORDER BY created_at DESC LIMIT 6",
        (student_id,),
    ).fetchall()

    interview_count = db.execute(
        "SELECT COUNT(*) as cnt FROM interview_results WHERE student_id = ?", (student_id,)
    ).fetchone()["cnt"]

    return render_template(
        "dashboard.html",
        student=student,
        profile=profile,
        assessments=assessments,
        total_assessments=total_assessments,
        completed_projects=completed_projects,
        total_projects=total_projects,
        roadmap=roadmap,
        roadmap_progress=roadmap_progress,
        recommended_tasks=recommended_tasks[:4],
        activities=activities,
        interview_count=interview_count,
    )


@main_bp.route("/career-guidance")
@login_required
def career_guidance():
    student_id = session["student_id"]
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE student_id = ?", (student_id,)).fetchone()
    history = db.execute(
        "SELECT * FROM career_recommendations WHERE student_id = ? ORDER BY created_at DESC LIMIT 3",
        (student_id,),
    ).fetchall()

    parsed_history = []
    for row in history:
        parsed_history.append(
            {
                "id": row["id"],
                "interests": row["interests"],
                "education": row["education"],
                "skills": row["skills"],
                "location": row["location"],
                "created_at": row["created_at"],
                "recommendations": json.loads(row["recommendations_json"]),
            }
        )

    return render_template("career_guidance.html", profile=profile, history=parsed_history)


@main_bp.route("/assessments")
@login_required
def assessments():
    student_id = session["student_id"]
    db = get_db()
    history = db.execute(
        "SELECT * FROM assessments WHERE student_id = ? ORDER BY created_at DESC LIMIT 15",
        (student_id,),
    ).fetchall()
    skills = list(QUIZ_BANK.keys())
    return render_template("assessments.html", skills=skills, history=history)


@main_bp.route("/roadmap")
@login_required
def roadmap():
    student_id = session["student_id"]
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE student_id = ?", (student_id,)).fetchone()
    roadmaps = db.execute(
        "SELECT * FROM learning_roadmaps WHERE student_id = ? ORDER BY updated_at DESC",
        (student_id,),
    ).fetchall()

    parsed_roadmaps = []
    for rm in roadmaps:
        parsed_roadmaps.append(
            {
                "id": rm["id"],
                "title": rm["title"],
                "level": rm["level"],
                "target_role": rm["target_role"],
                "daily_goal": rm["daily_goal"],
                "progress_percent": rm["progress_percent"],
                "weeks": json.loads(rm["weeks_json"]),
                "updated_at": rm["updated_at"],
            }
        )

    return render_template("roadmap.html", profile=profile, roadmaps=parsed_roadmaps)


@main_bp.route("/projects")
@login_required
def projects():
    student_id = session["student_id"]
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE student_id = ?", (student_id,)).fetchone()
    saved_rows = db.execute(
        "SELECT * FROM projects WHERE student_id = ? ORDER BY created_at DESC",
        (student_id,),
    ).fetchall()

    saved_projects = []
    for row in saved_rows:
        saved_projects.append(
            {
                "id": row["id"],
                "title": row["title"],
                "category": row["category"],
                "difficulty": row["difficulty"],
                "description": row["description"],
                "technologies": json.loads(row["technologies_json"]),
                "roadmap": json.loads(row["roadmap_json"]),
                "is_hackathon": bool(row["is_hackathon"]),
                "status": row["status"],
            }
        )

    return render_template("projects.html", profile=profile, saved_projects=saved_projects)


@main_bp.route("/resume")
@login_required
def resume():
    student_id = session["student_id"]
    db = get_db()
    student = db.execute("SELECT full_name, email FROM students WHERE id = ?", (student_id,)).fetchone()
    profile = db.execute("SELECT * FROM profiles WHERE student_id = ?", (student_id,)).fetchone()
    res = db.execute("SELECT * FROM resumes WHERE student_id = ?", (student_id,)).fetchone()

    resume_data = {
        "full_name": (res["full_name"] if res and res["full_name"] else student["full_name"]),
        "email": (res["email"] if res and res["email"] else student["email"]),
        "phone": res["phone"] if res else "",
        "location": (res["location"] if res and res["location"] else (profile["location"] if profile else "")),
        "linkedin": res["linkedin"] if res else "",
        "github": res["github"] if res else "",
        "summary": res["summary"] if res else "",
        "skills_text": (res["skills_text"] if res and res["skills_text"] else (profile["skills"] if profile else "")),
        "education": json.loads(res["education_json"]) if res and res["education_json"] else [],
        "projects": json.loads(res["projects_json"]) if res and res["projects_json"] else [],
        "experience": json.loads(res["experience_json"]) if res and res["experience_json"] else [],
        "certifications_text": res["certifications_text"] if res else "",
    }
    return render_template("resume.html", resume=resume_data)


@main_bp.route("/interviews")
@login_required
def interviews():
    student_id = session["student_id"]
    db = get_db()
    results = db.execute(
        "SELECT * FROM interview_results WHERE student_id = ? ORDER BY created_at DESC LIMIT 12",
        (student_id,),
    ).fetchall()

    return render_template(
        "interviews.html",
        technical_questions=TECHNICAL_QUESTIONS,
        hr_questions=HR_QUESTIONS,
        mcqs=INTERVIEW_MCQS,
        results=results,
    )
