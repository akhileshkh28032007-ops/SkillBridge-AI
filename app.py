import os
from flask import Flask, jsonify, render_template, request, session
from configuration.config import Config
from database.db import close_db, get_db, init_db
from database.seed import seed_demo_data
from routes import api_bp, auth_bp, main_bp


def create_app():
    """Application factory for SkillBridge AI."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure database schema and demo data exist
    init_db()
    seed_demo_data()

    # Register teardown and blueprints
    app.teardown_appcontext(close_db)
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    @app.errorhandler(404)
    def handle_not_found(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "API endpoint not found."}), 404
        return render_template("landing.html"), 404

    @app.errorhandler(500)
    def handle_server_error(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "An unexpected server error occurred."}), 500
        return "Internal Server Error. Please try again later.", 500

    @app.context_processor
    def inject_student():
        student_id = session.get("student_id")
        if not student_id:
            return {"current_student": None, "current_profile": None}
        db = get_db()
        student = db.execute(
            "SELECT id, full_name, email FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        if not student:
            session.clear()
            return {"current_student": None, "current_profile": None}
        profile = db.execute(
            "SELECT * FROM profiles WHERE student_id = ?", (student_id,)
        ).fetchone()
        return {"current_student": student, "current_profile": profile}

    return app


app = create_app()

if __name__ == "__main__":
    host = "0.0.0.0" if Config.IS_RENDER else "127.0.0.1"
    app.run(host=host, port=Config.PORT, debug=Config.DEBUG)
