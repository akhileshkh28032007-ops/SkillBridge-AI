from functools import wraps
from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from database.db import get_db, log_activity, recalculate_readiness

auth_bp = Blueprint("auth", __name__)


def login_required(view):
    """Protect authenticated routes and redirect unauthenticated users to login."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "student_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required. Please log in."}), 401
            flash("Please log in to access your SkillBridge AI workspace.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if "student_id" in session:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        university = request.form.get("university", "").strip()
        degree = request.form.get("degree", "").strip() or "B.Tech / B.S. Computer Science"
        graduation_year = request.form.get("graduation_year", "").strip() or "2027"
        location = request.form.get("location", "").strip() or "India"
        target_role = request.form.get("target_role", "").strip() or "Full-Stack Software Engineer"
        skills = request.form.get("skills", "").strip() or "Python, HTML, CSS, JavaScript"
        interests = request.form.get("interests", "").strip() or "AI, Web Development"

        errors = []
        if len(full_name) < 2:
            errors.append("Full name must be at least 2 characters.")
        if "@" not in email or "." not in email:
            errors.append("Please enter a valid email address.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        db = get_db()
        if not errors:
            existing = db.execute("SELECT id FROM students WHERE email = ?", (email,)).fetchone()
            if existing:
                errors.append("An account with this email already exists. Please log in.")

        if errors:
            for err in errors:
                flash(err, "error")
            return render_template("register.html", form=request.form), 400

        password_hash = generate_password_hash(password)
        cur = db.execute(
            "INSERT INTO students (full_name, email, password_hash) VALUES (?, ?, ?)",
            (full_name, email, password_hash),
        )
        student_id = cur.lastrowid

        db.execute(
            """
            INSERT INTO profiles (
                student_id, university, degree, graduation_year, location,
                interests, skills, target_role, career_readiness_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (student_id, university, degree, graduation_year, location, interests, skills, target_role, 35),
        )
        db.execute(
            """
            INSERT INTO resumes (student_id, full_name, email, location, skills_text)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, full_name, email, location, skills),
        )
        db.commit()

        session.clear()
        session["student_id"] = student_id
        session["student_name"] = full_name
        session.permanent = True

        log_activity(student_id, "account", f"Joined SkillBridge AI targeting {target_role}")
        flash(f"Welcome to SkillBridge AI, {full_name}! Your career workspace is ready.", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("register.html", form={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "student_id" in session:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "error")
            return render_template("login.html"), 400

        db = get_db()
        student = db.execute("SELECT * FROM students WHERE email = ?", (email,)).fetchone()

        if student is None or not check_password_hash(student["password_hash"], password):
            flash("Invalid email or password. Please try again.", "error")
            return render_template("login.html"), 401

        session.clear()
        session["student_id"] = student["id"]
        session["student_name"] = student["full_name"]
        session.permanent = True

        flash(f"Welcome back, {student['full_name']}!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("main.landing"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    student_id = session["student_id"]
    db = get_db()

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        university = request.form.get("university", "").strip()
        degree = request.form.get("degree", "").strip()
        graduation_year = request.form.get("graduation_year", "").strip()
        location = request.form.get("location", "").strip()
        target_role = request.form.get("target_role", "").strip()
        skills = request.form.get("skills", "").strip()
        interests = request.form.get("interests", "").strip()
        bio = request.form.get("bio", "").strip()

        if len(full_name) < 2:
            flash("Full name cannot be empty.", "error")
        else:
            db.execute("UPDATE students SET full_name = ? WHERE id = ?", (full_name, student_id))
            db.execute(
                """
                UPDATE profiles
                SET university = ?, degree = ?, graduation_year = ?, location = ?,
                    target_role = ?, skills = ?, interests = ?, bio = ?, updated_at = CURRENT_TIMESTAMP
                WHERE student_id = ?
                """,
                (university, degree, graduation_year, location, target_role, skills, interests, bio, student_id),
            )
            db.commit()
            session["student_name"] = full_name
            recalculate_readiness(student_id)
            log_activity(student_id, "profile", "Updated student profile and career preferences")
            flash("Profile updated successfully!", "success")
            return redirect(url_for("auth.profile"))

    student = db.execute("SELECT id, full_name, email, created_at FROM students WHERE id = ?", (student_id,)).fetchone()
    prof = db.execute("SELECT * FROM profiles WHERE student_id = ?", (student_id,)).fetchone()
    return render_template("profile.html", student=student, profile=prof)
