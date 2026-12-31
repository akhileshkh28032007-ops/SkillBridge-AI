import json
import re
import requests
from configuration.config import Config


def _has_valid_api_key():
    key = Config.GEMINI_API_KEY
    return bool(key and key != "your_gemini_api_key_here" and len(key) > 10)


def _call_gemini(prompt, system_instruction=None, temperature=0.7):
    """Call Gemini REST API securely from the backend. Returns text or None on failure."""
    if not _has_valid_api_key():
        return None

    model = Config.GEMINI_MODEL or "gemini-2.5-flash"
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={Config.GEMINI_API_KEY}"
    )

    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": 2048,
        },
    }
    if system_instruction:
        payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    try:
        resp = requests.post(url, json=payload, timeout=25)
        if resp.status_code != 200:
            return None
        data = resp.json()
        candidates = data.get("candidates", [])
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts", [])
        return "".join(p.get("text", "") for p in parts).strip()
    except Exception:
        return None


def _extract_json(text):
    """Extract JSON array or object from model output."""
    if not text:
        return None
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.MULTILINE)
    try:
        return json.loads(cleaned)
    except Exception:
        match = re.search(r"(\[.*\]|\{.*\})", cleaned, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except Exception:
                return None
    return None


def generate_career_guidance(interests, education, skills, location="India"):
    """Return 3-4 tailored career recommendations with salary context and learning steps."""
    prompt = f"""
You are a senior career counselor for university students.
Student details:
- Interests: {interests}
- Education: {education}
- Current Skills: {skills}
- Location / Market Context: {location}

Recommend 3 distinct, realistic career paths. Return ONLY valid JSON as an array of objects with keys:
- "title": string (career role title)
- "match_score": integer (70-98)
- "description": string (2-3 concise sentences)
- "required_skills": array of 5-6 strings
- "salary_range": string (realistic entry-to-mid level range in {location} currency/context)
- "learning_recommendations": array of 3 actionable next steps
"""
    raw = _call_gemini(prompt, temperature=0.6)
    parsed = _extract_json(raw)
    if isinstance(parsed, list) and len(parsed) > 0:
        return {"source": "gemini", "recommendations": parsed}

    # Intelligent location-aware fallback when API key is missing/unavailable
    loc_lower = (location or "").lower()
    if any(k in loc_lower for k in ["india", "bengaluru", "bangalore", "hyderabad", "mumbai", "delhi", "pune"]):
        sal_1 = "₹6 LPA – ₹14 LPA (Entry to Mid-level in India)"
        sal_2 = "₹7 LPA – ₹16 LPA (Entry to Mid-level in India)"
        sal_3 = "₹5.5 LPA – ₹12 LPA (Entry to Mid-level in India)"
    elif any(k in loc_lower for k in ["uk", "london", "britain"]):
        sal_1 = "£35,000 – £60,000 / year (UK Market)"
        sal_2 = "£40,000 – £68,000 / year (UK Market)"
        sal_3 = "£32,000 – £55,000 / year (UK Market)"
    elif any(k in loc_lower for k in ["europe", "germany", "berlin", "france", "netherlands"]):
        sal_1 = "€45,000 – €72,000 / year (EU Market)"
        sal_2 = "€50,000 – €78,000 / year (EU Market)"
        sal_3 = "€42,000 – €65,000 / year (EU Market)"
    else:
        sal_1 = "$75,000 – $115,000 / year (US / Global Remote)"
        sal_2 = "$85,000 – $130,000 / year (US / Global Remote)"
        sal_3 = "$70,000 – $105,000 / year (US / Global Remote)"

    skills_lower = (skills + " " + interests).lower()
    recs = [
        {
            "title": "Full-Stack AI Application Engineer",
            "match_score": 92 if ("python" in skills_lower or "ai" in skills_lower) else 85,
            "description": (
                f"Combines modern web engineering with generative AI integration, ideal for {education} "
                f"students interested in {interests or 'building intelligent products'}."
            ),
            "required_skills": ["Python", "Flask / FastAPI", "JavaScript", "SQL / SQLite", "LLM APIs", "REST Architecture"],
            "salary_range": sal_1,
            "learning_recommendations": [
                "Build 2 end-to-end web apps integrating Gemini API with persistent databases",
                "Complete SkillBridge AI Intermediate & Advanced Python assessments",
                "Practice system design basics for scalable API backends",
            ],
        },
        {
            "title": "Software Development Engineer (Backend & Cloud)",
            "match_score": 88,
            "description": (
                "Focuses on designing reliable APIs, data pipelines, and cloud-native services that power "
                "high-traffic student and enterprise platforms."
            ),
            "required_skills": ["Python or Java", "Data Structures & Algorithms", "SQL", "Docker", "Git", "Unit Testing"],
            "salary_range": sal_2,
            "learning_recommendations": [
                "Solve 3 DSA problems daily on arrays, trees, and dynamic programming",
                "Learn containerization with Docker and deploy a Flask service",
                "Practice backend mock interviews in the Interview Prep hub",
            ],
        },
        {
            "title": "Frontend & Product UI Engineer",
            "match_score": 83 if ("html" in skills_lower or "javascript" in skills_lower) else 79,
            "description": (
                "Crafts responsive, accessible, data-rich user interfaces and interactive dashboards "
                "using modern JavaScript, CSS architecture, and visualization libraries."
            ),
            "required_skills": ["HTML5", "CSS3 / Tailwind", "JavaScript (ES6+)", "Chart.js", "REST APIs", "UI/UX Principles"],
            "salary_range": sal_3,
            "learning_recommendations": [
                "Master asynchronous JavaScript (fetch, promises, state management)",
                "Build an interactive analytics dashboard with Chart.js",
                "Create a polished portfolio showcasing live deployed demos",
            ],
        },
    ]
    return {"source": "fallback", "recommendations": recs}


def generate_project_ideas(skills, difficulty="Intermediate", category="Web & AI", hackathon=False):
    """Generate structured project ideas with tech stack and implementation roadmap."""
    hack_note = "Optimize for a 24-48 hour Hackathon MVP with high demo impact." if hackathon else "Design as a portfolio-ready capstone project."
    prompt = f"""
Generate 2 creative, practical student software projects.
- Student skills: {skills}
- Difficulty: {difficulty}
- Category: {category}
- Mode: {hack_note}

Return ONLY valid JSON as an array of 2 objects with keys:
- "title": string
- "category": string
- "difficulty": "{difficulty}"
- "description": string (2-3 sentences)
- "technologies": array of 4-6 strings
- "roadmap": array of 4-5 step-by-step implementation milestones
- "is_hackathon": {str(hackathon).lower()}
"""
    raw = _call_gemini(prompt, temperature=0.75)
    parsed = _extract_json(raw)
    if isinstance(parsed, list) and len(parsed) > 0:
        return {"source": "gemini", "projects": parsed}

    skill_list = [s.strip() for s in (skills or "Python, JavaScript, HTML, CSS").split(",") if s.strip()][:5]
    if not skill_list:
        skill_list = ["Python", "Flask", "JavaScript", "SQLite"]

    projects = [
        {
            "title": f"{'Hackathon MVP: ' if hackathon else ''}AI Study & Code Mentor ({category})",
            "category": category,
            "difficulty": difficulty,
            "description": (
                f"An intelligent {difficulty.lower()}-level platform built with {', '.join(skill_list[:3])} "
                f"that helps students break down complex topics, track milestones, and receive instant feedback."
            ),
            "technologies": skill_list + (["Gemini API"] if "Gemini API" not in skill_list else []),
            "roadmap": [
                "Define database schema for user progress and saved study sessions",
                "Build core backend API routes with input validation",
                "Create responsive glassmorphism UI with interactive progress charts",
                "Integrate AI prompt workflow with graceful error handling",
                "Deploy live demo and prepare 3-minute pitch deck",
            ],
            "is_hackathon": hackathon,
        },
        {
            "title": f"{'24h Sprint: ' if hackathon else ''}Campus Skill & Placement Radar",
            "category": category,
            "difficulty": difficulty,
            "description": (
                "Analyzes student project portfolios against real job descriptions to highlight skill gaps "
                "and generate weekly micro-learning challenges."
            ),
            "technologies": skill_list + ["Chart.js", "SQLite"],
            "roadmap": [
                "Implement skill-matching engine and scoring rubric",
                "Build interactive skill gap radar chart using Chart.js",
                "Add weekly goal tracker persisted in SQLite",
                "Export shareable PDF readiness report",
            ],
            "is_hackathon": hackathon,
        },
    ]
    return {"source": "fallback", "projects": projects}


def generate_learning_roadmap(target_role, level="Intermediate", daily_goal="2 hours/day"):
    """Generate a 3-week structured learning roadmap."""
    prompt = f"""
Create a personalized 3-week learning roadmap for a student.
- Target Role: {target_role}
- Current Level: {level}
- Daily Commitment: {daily_goal}

Return ONLY valid JSON object with keys:
- "title": string
- "weeks": array of 3 objects, each having:
  - "week": integer (1, 2, 3)
  - "title": string
  - "course": string (recommended course or resource)
  - "tasks": array of 3 objects with "id" (e.g. "w1t1"), "title" (string), "done" (false)
"""
    raw = _call_gemini(prompt, temperature=0.6)
    parsed = _extract_json(raw)
    if isinstance(parsed, dict) and "weeks" in parsed:
        return {"source": "gemini", "roadmap": parsed}

    roadmap = {
        "title": f"{target_role} ({level} Track)",
        "weeks": [
            {
                "week": 1,
                "title": f"Core Foundations for {target_role}",
                "course": "CS50 / Official Language Documentation & Practice",
                "tasks": [
                    {"id": "w1t1", "title": f"Review core syntax, data structures & problem solving ({level})", "done": False},
                    {"id": "w1t2", "title": "Complete 2 SkillBridge AI skill assessments above 75%", "done": False},
                    {"id": "w1t3", "title": "Set up Git workflow and build a clean starter repo", "done": False},
                ],
            },
            {
                "week": 2,
                "title": "Applied Full-Stack & Project Building",
                "course": "Full-Stack Open / Flask & Modern JS Deep Dive",
                "tasks": [
                    {"id": "w2t1", "title": "Design relational SQLite schema & RESTful endpoints", "done": False},
                    {"id": "w2t2", "title": "Build responsive frontend UI with interactive charts", "done": False},
                    {"id": "w2t3", "title": "Complete 1 portfolio project from AI Project Generator", "done": False},
                ],
            },
            {
                "week": 3,
                "title": "Interview Readiness & Career Launch",
                "course": "Tech Interview Handbook & System Design Primer",
                "tasks": [
                    {"id": "w3t1", "title": "Update ATS Resume in Resume Builder and export PDF", "done": False},
                    {"id": "w3t2", "title": "Complete 3 Technical & HR Mock Interviews", "done": False},
                    {"id": "w3t3", "title": "Apply to 5 internships/roles with tailored projects", "done": False},
                ],
            },
        ],
    }
    return {"source": "fallback", "roadmap": roadmap}


def evaluate_interview_answer(question, user_answer, interview_type="Technical"):
    """Evaluate a student's mock interview answer and return score (0-100) + feedback."""
    prompt = f"""
You are a senior technical interviewer evaluating a student's {interview_type} interview answer.
Question: {question}
Student Answer: {user_answer}

Return ONLY valid JSON object with keys:
- "score": integer (0 to 100)
- "feedback": string (3-4 constructive sentences: strengths, missing points, and how to improve)
"""
    raw = _call_gemini(prompt, temperature=0.4)
    parsed = _extract_json(raw)
    if isinstance(parsed, dict) and "score" in parsed and "feedback" in parsed:
        score = max(0, min(100, int(parsed["score"])))
        return {"source": "gemini", "score": score, "feedback": parsed["feedback"]}

    words = len((user_answer or "").split())
    if words < 8:
        score = 48
        feedback = (
            "Your answer is quite brief. In a real interview, aim for 3–5 structured sentences: "
            "define the core concept, explain how it works under the hood, and give a concrete example from a project."
        )
    elif words < 25:
        score = 72
        feedback = (
            "Good foundational response! You covered the main idea clearly. To push this to a 90+ answer, "
            "mention edge cases, trade-offs, or a real-world scenario where you applied this."
        )
    else:
        score = 86
        feedback = (
            "Well-structured and detailed response! You communicated clearly with solid depth. "
            "Consider summarizing your key takeaway in the final sentence for maximum impact."
        )
    return {"source": "fallback", "score": score, "feedback": feedback}


def chat_with_assistant(user_message, student_context=None, history=None):
    """AI Personal Assistant chatbot with student context."""
    ctx = student_context or {}
    system_instruction = (
        "You are SkillBridge AI, an encouraging, practical career & learning mentor for students. "
        "Give concise, actionable advice (under 180 words unless asked for detail). "
        f"Student context: Name={ctx.get('name', 'Student')}, "
        f"Target Role={ctx.get('target_role', 'Software Engineer')}, "
        f"Skills={ctx.get('skills', 'Not specified')}, "
        f"Readiness Score={ctx.get('readiness', 50)}/100."
    )

    conv_prompt = ""
    if history:
        recent = history[-6:]
        for item in recent:
            conv_prompt += f"{item['role'].upper()}: {item['message']}\n"
    conv_prompt += f"USER: {user_message}"

    reply = _call_gemini(conv_prompt, system_instruction=system_instruction, temperature=0.7)
    if reply:
        return {"source": "gemini", "reply": reply}

    msg_lower = user_message.lower()
    name = ctx.get("name", "there").split()[0]
    role = ctx.get("target_role") or "Software Engineer"

    if any(w in msg_lower for w in ["resume", "cv", "pdf"]):
        reply = (
            f"Hi {name}! For your **{role}** resume, lead with a 2-line summary, list your verified skills "
            "from SkillBridge Assessments, and highlight 2–3 projects with measurable outcomes. "
            "You can build and download your ATS-ready PDF directly in the **Resume Builder** tab!"
        )
    elif any(w in msg_lower for w in ["interview", "mock", "hr", "dsa"]):
        reply = (
            f"Great focus, {name}! For **{role}** interviews, use the STAR method for HR questions "
            "and explain time/space complexity aloud for technical ones. Try the **Mock Interview** mode "
            "in Interview Prep to get instant feedback and boost your readiness score."
        )
    elif any(w in msg_lower for w in ["project", "hackathon", "build"]):
        reply = (
            "Building real projects is the fastest way to stand out! Head to **AI Project Generator**, "
            "pick your current skills, and generate a Hackathon or Capstone roadmap. Marking projects "
            "as Completed automatically updates your Career Readiness Score."
        )
    elif any(w in msg_lower for w in ["roadmap", "learn", "skill", "career"]):
        reply = (
            f"To accelerate toward **{role}**, start by taking a **Skill Assessment** (Python, JS, Java, C, HTML, CSS) "
            "to benchmark your level, then follow your **Learning Roadmap** daily goals. "
            "Want me to suggest a specific 7-day study sprint?"
        )
    else:
        reply = (
            f"Hey {name}! I'm SkillBridge AI, your career co-pilot. Right now your Career Readiness Score is "
            f"**{ctx.get('readiness', 50)}/100** for **{role}**. Ask me about career paths, project ideas, "
            "resume tips, or interview prep — I'm here to help!"
        )

    return {"source": "fallback", "reply": reply}
