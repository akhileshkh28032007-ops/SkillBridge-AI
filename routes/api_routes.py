import json
from flask import Blueprint, Response, jsonify, request, session
from database.db import get_db, log_activity, recalculate_readiness
from routes.auth_routes import login_required
from services.gemini_service import (
    chat_with_assistant,
    evaluate_interview_answer,
    generate_career_guidance,
    generate_learning_roadmap,
    generate_project_ideas,
)
from services.interview_data import INTERVIEW_MCQS
from services.pdf_service import generate_resume_pdf
from services.quiz_data import QUIZ_BANK

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/dashboard-stats", methods=["GET"])
@login_required
def dashboard_stats():
    student_id = session["student_id"]
    db = get_db()

    all_skills = list(QUIZ_BANK.keys())
    rows = db.execute(
        "SELECT skill_name, MAX(percentage) as best_pct FROM assessments WHERE student_id = ? GROUP BY skill_name",
        (student_id,),
    ).fetchall()
    score_map = {r["skill_name"]: r["best_pct"] for r in rows}
    skill_scores = [score_map.get(s, 0) for s in all_skills]

    roadmap = db.execute(
        "SELECT weeks_json, progress_percent FROM learning_roadmaps WHERE student_id = ? ORDER BY updated_at DESC LIMIT 1",
        (student_id,),
    ).fetchone()

    week_labels = ["Week 1", "Week 2", "Week 3"]
    week_progress = [0, 0, 0]
    if roadmap:
        weeks = json.loads(roadmap["weeks_json"])
        week_labels = [f"Week {w['week']}" for w in weeks]
        week_progress = []
        for w in weeks:
            tasks = w.get("tasks", [])
            done = sum(1 for t in tasks if t.get("done"))
            week_progress.append(int((done / len(tasks)) * 100) if tasks else 0)

    profile = db.execute(
        "SELECT career_readiness_score FROM profiles WHERE student_id = ?", (student_id,)
    ).fetchone()

    return jsonify(
        {
            "skills": all_skills,
            "skill_scores": skill_scores,
            "week_labels": week_labels,
            "week_progress": week_progress,
            "readiness_score": profile["career_readiness_score"] if profile else 45,
        }
    )


@api_bp.route("/career-guidance", methods=["POST"])
@login_required
def api_career_guidance():
    data = request.get_json(silent=True) or {}
    interests = (data.get("interests") or "").strip()
    education = (data.get("education") or "").strip()
    skills = (data.get("skills") or "").strip()
    location = (data.get("location") or "India").strip()

    if not interests or not skills:
        return jsonify({"error": "Please enter both your interests and current skills."}), 400

    result = generate_career_guidance(interests, education or "Undergraduate Student", skills, location)
    student_id = session["student_id"]
    db = get_db()
    db.execute(
        """
        INSERT INTO career_recommendations (student_id, interests, education, skills, location, recommendations_json)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (student_id, interests, education, skills, location, json.dumps(result["recommendations"])),
    )
    db.commit()
    log_activity(student_id, "career", f"Generated AI career recommendations for {location}")

    return jsonify(result)


@api_bp.route("/assessments/<skill>", methods=["GET"])
@login_required
def get_assessment_quiz(skill):
    if skill not in QUIZ_BANK:
        return jsonify({"error": f"Unknown skill '{skill}'"}), 404

    questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in QUIZ_BANK[skill]
    ]
    return jsonify({"skill": skill, "questions": questions})


@api_bp.route("/assessments/submit", methods=["POST"])
@login_required
def submit_assessment():
    data = request.get_json(silent=True) or {}
    skill = data.get("skill")
    answers = data.get("answers") or {}

    if skill not in QUIZ_BANK:
        return jsonify({"error": "Invalid skill selected."}), 400

    questions = QUIZ_BANK[skill]
    score = 0
    review = []

    for q in questions:
        qid = str(q["id"])
        selected = answers.get(qid)
        sel_idx = None
        if selected is not None:
            try:
                sel_idx = int(selected)
            except (ValueError, TypeError):
                return jsonify({"error": "Invalid answer format."}), 400
        is_correct = sel_idx is not None and sel_idx == q["answer"]
        if is_correct:
            score += 1
        review.append(
            {
                "id": q["id"],
                "question": q["question"],
                "selected": selected,
                "correct_index": q["answer"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
        )

    total = len(questions)
    percentage = int((score / total) * 100)
    if percentage >= 80:
        skill_level = "Advanced"
    elif percentage >= 50:
        skill_level = "Intermediate"
    else:
        skill_level = "Beginner"

    student_id = session["student_id"]
    db = get_db()
    db.execute(
        """
        INSERT INTO assessments (student_id, skill_name, score, total_questions, percentage, skill_level, answers_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (student_id, skill, score, total, percentage, skill_level, json.dumps(answers)),
    )
    db.commit()

    readiness = recalculate_readiness(student_id)
    log_activity(student_id, "assessment", f"Scored {percentage}% ({skill_level}) in {skill} Assessment")

    return jsonify(
        {
            "skill": skill,
            "score": score,
            "total": total,
            "percentage": percentage,
            "skill_level": skill_level,
            "readiness_score": readiness,
            "review": review,
        }
    )


@api_bp.route("/roadmap/generate", methods=["POST"])
@login_required
def api_generate_roadmap():
    data = request.get_json(silent=True) or {}
    target_role = (data.get("target_role") or "").strip()
    level = (data.get("level") or "Intermediate").strip()
    daily_goal = (data.get("daily_goal") or "2 hours/day").strip()

    if not target_role:
        return jsonify({"error": "Please specify a target role."}), 400

    res = generate_learning_roadmap(target_role, level, daily_goal)
    roadmap_obj = res["roadmap"]

    student_id = session["student_id"]
    db = get_db()
    cur = db.execute(
        """
        INSERT INTO learning_roadmaps (student_id, title, level, target_role, daily_goal, weeks_json, progress_percent)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_id,
            roadmap_obj.get("title", f"{target_role} Roadmap"),
            level,
            target_role,
            daily_goal,
            json.dumps(roadmap_obj.get("weeks", [])),
            0,
        ),
    )
    db.commit()
    recalculate_readiness(student_id)
    log_activity(student_id, "roadmap", f"Created {level} learning roadmap for {target_role}")

    return jsonify({"id": cur.lastrowid, "source": res["source"], "roadmap": roadmap_obj})


@api_bp.route("/roadmap/toggle-task", methods=["POST"])
@login_required
def api_toggle_roadmap_task():
    data = request.get_json(silent=True) or {}
    roadmap_id = data.get("roadmap_id")
    task_id = data.get("task_id")

    student_id = session["student_id"]
    db = get_db()
    rm = db.execute(
        "SELECT * FROM learning_roadmaps WHERE id = ? AND student_id = ?",
        (roadmap_id, student_id),
    ).fetchone()

    if not rm:
        return jsonify({"error": "Roadmap not found."}), 404

    weeks = json.loads(rm["weeks_json"])
    total_tasks = 0
    done_tasks = 0
    found = False

    for w in weeks:
        for t in w.get("tasks", []):
            if t.get("id") == task_id:
                t["done"] = not bool(t.get("done"))
                found = True
            total_tasks += 1
            if t.get("done"):
                done_tasks += 1

    if not found:
        return jsonify({"error": "Task not found."}), 404

    progress = int((done_tasks / total_tasks) * 100) if total_tasks else 0
    db.execute(
        "UPDATE learning_roadmaps SET weeks_json = ?, progress_percent = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (json.dumps(weeks), progress, roadmap_id),
    )
    db.commit()
    readiness = recalculate_readiness(student_id)

    return jsonify({"progress_percent": progress, "readiness_score": readiness})


@api_bp.route("/projects/generate", methods=["POST"])
@login_required
def api_generate_projects():
    data = request.get_json(silent=True) or {}
    skills = (data.get("skills") or "").strip()
    difficulty = (data.get("difficulty") or "Intermediate").strip()
    category = (data.get("category") or "Web & AI").strip()
    hackathon = bool(data.get("hackathon", False))

    if not skills:
        return jsonify({"error": "Please enter at least one skill."}), 400

    result = generate_project_ideas(skills, difficulty, category, hackathon)
    return jsonify(result)


@api_bp.route("/projects/save", methods=["POST"])
@login_required
def api_save_project():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Project title is required."}), 400

    student_id = session["student_id"]
    db = get_db()
    cur = db.execute(
        """
        INSERT INTO projects (
            student_id, title, category, difficulty, description,
            technologies_json, roadmap_json, is_hackathon, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_id,
            title,
            data.get("category", "Web & AI"),
            data.get("difficulty", "Intermediate"),
            data.get("description", ""),
            json.dumps(data.get("technologies", [])),
            json.dumps(data.get("roadmap", [])),
            1 if data.get("is_hackathon") else 0,
            "in_progress",
        ),
    )
    db.commit()
    recalculate_readiness(student_id)
    log_activity(student_id, "project", f"Saved project: {title}")
    return jsonify({"id": cur.lastrowid, "message": "Project saved to your workspace!"})


@api_bp.route("/projects/status", methods=["POST"])
@login_required
def api_update_project_status():
    data = request.get_json(silent=True) or {}
    project_id = data.get("project_id")
    status = data.get("status")
    if status not in ("saved", "in_progress", "completed"):
        return jsonify({"error": "Invalid status."}), 400

    student_id = session["student_id"]
    db = get_db()
    proj = db.execute(
        "SELECT title FROM projects WHERE id = ? AND student_id = ?", (project_id, student_id)
    ).fetchone()
    if not proj:
        return jsonify({"error": "Project not found."}), 404

    db.execute(
        "UPDATE projects SET status = ? WHERE id = ? AND student_id = ?",
        (status, project_id, student_id),
    )
    db.commit()
    readiness = recalculate_readiness(student_id)
    if status == "completed":
        log_activity(student_id, "project", f"Completed project: {proj['title']}")

    return jsonify({"status": status, "readiness_score": readiness})


@api_bp.route("/projects/delete", methods=["POST"])
@login_required
def api_delete_project():
    data = request.get_json(silent=True) or {}
    project_id = data.get("project_id")
    student_id = session["student_id"]
    db = get_db()
    db.execute("DELETE FROM projects WHERE id = ? AND student_id = ?", (project_id, student_id))
    db.commit()
    recalculate_readiness(student_id)
    return jsonify({"deleted": True})


@api_bp.route("/resume/save", methods=["POST"])
@login_required
def api_save_resume():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    if not full_name:
        return jsonify({"error": "Full name is required on your resume."}), 400

    student_id = session["student_id"]
    db = get_db()
    existing = db.execute("SELECT id FROM resumes WHERE student_id = ?", (student_id,)).fetchone()

    fields = (
        full_name,
        data.get("email", ""),
        data.get("phone", ""),
        data.get("location", ""),
        data.get("linkedin", ""),
        data.get("github", ""),
        data.get("summary", ""),
        json.dumps(data.get("education", [])),
        data.get("skills_text", ""),
        json.dumps(data.get("projects", [])),
        json.dumps(data.get("experience", [])),
        data.get("certifications_text", ""),
    )

    if existing:
        db.execute(
            """
            UPDATE resumes SET
                full_name=?, email=?, phone=?, location=?, linkedin=?, github=?,
                summary=?, education_json=?, skills_text=?, projects_json=?,
                experience_json=?, certifications_text=?, updated_at=CURRENT_TIMESTAMP
            WHERE student_id=?
            """,
            (*fields, student_id),
        )
    else:
        db.execute(
            """
            INSERT INTO resumes (
                full_name, email, phone, location, linkedin, github,
                summary, education_json, skills_text, projects_json,
                experience_json, certifications_text, student_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*fields, student_id),
        )
    db.commit()
    readiness = recalculate_readiness(student_id)
    log_activity(student_id, "resume", "Updated ATS Resume in Resume Builder")
    return jsonify({"message": "Resume saved successfully!", "readiness_score": readiness})


def _get_student_resume_dict(student_id):
    """Fetch the student's saved resume from SQLite, falling back to student/profile defaults."""
    db = get_db()
    res = db.execute("SELECT * FROM resumes WHERE student_id = ?", (student_id,)).fetchone()
    if res:
        return {
            "full_name": res["full_name"] or "",
            "email": res["email"] or "",
            "phone": res["phone"] or "",
            "location": res["location"] or "",
            "linkedin": res["linkedin"] or "",
            "github": res["github"] or "",
            "summary": res["summary"] or "",
            "education": json.loads(res["education_json"] or "[]"),
            "skills_text": res["skills_text"] or "",
            "projects": json.loads(res["projects_json"] or "[]"),
            "experience": json.loads(res["experience_json"] or "[]"),
            "certifications_text": res["certifications_text"] or "",
        }

    student = db.execute("SELECT full_name, email FROM students WHERE id = ?", (student_id,)).fetchone()
    profile = db.execute("SELECT location, skills FROM profiles WHERE student_id = ?", (student_id,)).fetchone()
    return {
        "full_name": student["full_name"] if student else "SkillBridge AI Student",
        "email": student["email"] if student else "",
        "phone": "",
        "location": profile["location"] if profile else "",
        "linkedin": "",
        "github": "",
        "summary": "",
        "education": [],
        "skills_text": profile["skills"] if profile else "",
        "projects": [],
        "experience": [],
        "certifications_text": "",
    }


@api_bp.route("/resume/pdf", methods=["GET", "POST"])
@login_required
def api_resume_pdf():
    student_id = session["student_id"]
    resume_data = _get_student_resume_dict(student_id)

    if request.method == "POST":
        posted = request.get_json(silent=True)
        if isinstance(posted, dict) and posted:
            for key in (
                "full_name", "email", "phone", "location", "linkedin",
                "github", "summary", "skills_text", "certifications_text",
            ):
                if key in posted and posted[key] is not None:
                    resume_data[key] = posted[key]
            for list_key in ("education", "projects", "experience"):
                if list_key in posted and isinstance(posted[list_key], list):
                    resume_data[list_key] = posted[list_key]

    try:
        pdf_buffer = generate_resume_pdf(resume_data)
        pdf_bytes = pdf_buffer.getvalue()
    except Exception:
        return jsonify({"error": "Failed to generate PDF resume. Please verify your resume fields and try again."}), 500

    return Response(
        pdf_bytes,
        status=200,
        mimetype="application/pdf",
        headers={
            "Content-Type": "application/pdf",
            "Content-Disposition": 'attachment; filename="SkillBridge_AI_Resume.pdf"',
            "Cache-Control": "no-store",
        },
    )


@api_bp.route("/interviews/evaluate", methods=["POST"])
@login_required
def api_evaluate_interview():
    data = request.get_json(silent=True) or {}
    interview_type = (data.get("interview_type") or "Mock").strip()
    topic = (data.get("topic") or "General").strip()
    question = (data.get("question") or "").strip()
    user_answer = (data.get("user_answer") or "").strip()

    if not question or len(user_answer) < 5:
        return jsonify({"error": "Please provide a meaningful answer (at least 5 characters)."}), 400

    result = evaluate_interview_answer(question, user_answer, interview_type)
    student_id = session["student_id"]
    db = get_db()
    db.execute(
        """
        INSERT INTO interview_results (student_id, interview_type, topic, question, user_answer, ai_feedback, score)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (student_id, interview_type, topic, question, user_answer, result["feedback"], result["score"]),
    )
    db.commit()
    readiness = recalculate_readiness(student_id)
    log_activity(student_id, "interview", f"Completed {interview_type} interview ({topic}) - Score: {result['score']}/100")

    return jsonify({**result, "readiness_score": readiness})


@api_bp.route("/interviews/mcq", methods=["POST"])
@login_required
def api_interview_mcq():
    data = request.get_json(silent=True) or {}
    mcq_id = data.get("id")
    selected = data.get("selected")

    question_obj = next((m for m in INTERVIEW_MCQS if m["id"] == mcq_id), None)
    if not question_obj:
        return jsonify({"error": "MCQ not found."}), 404

    try:
        sel_idx = int(selected) if selected is not None else None
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid option selected."}), 400

    if sel_idx is not None and not (0 <= sel_idx < len(question_obj["options"])):
        return jsonify({"error": "Selected option out of range."}), 400

    is_correct = sel_idx is not None and sel_idx == question_obj["answer"]
    score = 100 if is_correct else 0

    student_id = session["student_id"]
    db = get_db()
    db.execute(
        """
        INSERT INTO interview_results (student_id, interview_type, topic, question, user_answer, ai_feedback, score)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_id,
            "MCQ",
            question_obj["topic"],
            question_obj["question"],
            question_obj["options"][sel_idx] if sel_idx is not None else "",
            question_obj["explanation"],
            score,
        ),
    )
    db.commit()
    recalculate_readiness(student_id)

    return jsonify(
        {
            "is_correct": is_correct,
            "correct_index": question_obj["answer"],
            "explanation": question_obj["explanation"],
        }
    )


@api_bp.route("/chat/history", methods=["GET"])
@login_required
def api_chat_history():
    student_id = session["student_id"]
    db = get_db()
    rows = db.execute(
        "SELECT role, message, created_at FROM chat_history WHERE student_id = ? ORDER BY id DESC LIMIT 20",
        (student_id,),
    ).fetchall()
    messages = [{"role": r["role"], "message": r["message"], "created_at": r["created_at"]} for r in reversed(rows)]
    return jsonify({"messages": messages})


@api_bp.route("/chat", methods=["POST"])
@login_required
def api_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    student_id = session["student_id"]
    db = get_db()
    student = db.execute("SELECT full_name FROM students WHERE id = ?", (student_id,)).fetchone()
    profile = db.execute("SELECT * FROM profiles WHERE student_id = ?", (student_id,)).fetchone()
    history_rows = db.execute(
        "SELECT role, message FROM chat_history WHERE student_id = ? ORDER BY id DESC LIMIT 8",
        (student_id,),
    ).fetchall()
    history = [{"role": r["role"], "message": r["message"]} for r in reversed(history_rows)]

    ctx = {
        "name": student["full_name"] if student else "Student",
        "target_role": profile["target_role"] if profile else "Software Engineer",
        "skills": profile["skills"] if profile else "",
        "readiness": profile["career_readiness_score"] if profile else 50,
    }

    res = chat_with_assistant(message, student_context=ctx, history=history)

    db.execute(
        "INSERT INTO chat_history (student_id, role, message) VALUES (?, ?, ?)",
        (student_id, "user", message),
    )
    db.execute(
        "INSERT INTO chat_history (student_id, role, message) VALUES (?, ?, ?)",
        (student_id, "assistant", res["reply"]),
    )
    db.commit()

    return jsonify({"reply": res["reply"], "source": res["source"]})
