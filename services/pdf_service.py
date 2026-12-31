import io
from fpdf import FPDF


def _safe_text(value):
    """Normalize text for built-in PDF Helvetica font (latin-1 safe)."""
    if value is None:
        return ""
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "*",
        "\u20b9": "INR ",
        "\u20ac": "EUR ",
    }
    text = str(value).strip()
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


class ResumePDF(FPDF):
    def header(self):
        pass

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 130, 150)
        self.cell(0, 8, "Generated with SkillBridge AI - Empowering Students for Tomorrow", align="C")


def generate_resume_pdf(resume_data):
    """Generate a clean, ATS-friendly PDF resume and return a BytesIO buffer."""
    resume_data = resume_data or {}
    pdf = ResumePDF()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_page()

    # Header Banner
    full_name = _safe_text(resume_data.get("full_name")) or "SkillBridge AI Student"
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(15, 23, 42)
    pdf.set_x(pdf.l_margin)
    pdf.cell(0, 10, full_name, new_x="LMARGIN", new_y="NEXT")

    contact_parts = [
        _safe_text(resume_data.get("email")),
        _safe_text(resume_data.get("phone")),
        _safe_text(resume_data.get("location")),
        _safe_text(resume_data.get("linkedin")),
        _safe_text(resume_data.get("github")),
    ]
    contact_line = "  |  ".join([p for p in contact_parts if p])
    if contact_line:
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(71, 85, 105)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 5, contact_line)

    pdf.ln(3)
    pdf.set_draw_color(59, 130, 246)
    pdf.set_line_width(0.6)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    def section_heading(title):
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 11.5)
        pdf.set_text_color(30, 64, 175)
        pdf.cell(0, 7, title.upper(), new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(203, 213, 225)
        pdf.set_line_width(0.25)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2.5)

    has_body = False

    # Professional Summary
    summary = _safe_text(resume_data.get("summary"))
    if summary:
        has_body = True
        section_heading("Professional Summary")
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 5.2, summary)
        pdf.ln(4)

    # Technical Skills
    skills_text = _safe_text(resume_data.get("skills_text"))
    if skills_text:
        has_body = True
        section_heading("Technical Skills")
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 5.2, skills_text)
        pdf.ln(4)

    # Education
    education = [e for e in (resume_data.get("education") or []) if isinstance(e, dict) and any(e.values())]
    if education:
        has_body = True
        section_heading("Education")
        for edu in education:
            inst = _safe_text(edu.get("institution")) or "Institution"
            deg = _safe_text(edu.get("degree"))
            yr = _safe_text(edu.get("year"))
            gpa = _safe_text(edu.get("gpa"))
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.set_text_color(15, 23, 42)
            pdf.cell(135, 5.5, inst, new_x="RIGHT", new_y="TOP")
            pdf.set_font("Helvetica", "", 9.5)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(0, 5.5, yr, new_x="LMARGIN", new_y="NEXT", align="R")

            detail = f"{deg}" + (f"  |  GPA: {gpa}" if gpa else "")
            if detail:
                pdf.set_x(pdf.l_margin)
                pdf.set_font("Helvetica", "I", 9.8)
                pdf.set_text_color(51, 65, 85)
                pdf.multi_cell(0, 5, detail)
            pdf.ln(1.5)
        pdf.ln(2.5)

    # Projects
    projects = [p for p in (resume_data.get("projects") or []) if isinstance(p, dict) and any(p.values())]
    if projects:
        has_body = True
        section_heading("Key Projects")
        for proj in projects:
            name = _safe_text(proj.get("name")) or "Project"
            tech = _safe_text(proj.get("tech"))
            highlights = _safe_text(proj.get("highlights"))
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.set_text_color(15, 23, 42)
            title_line = f"{name}" + (f"  ({tech})" if tech else "")
            pdf.multi_cell(0, 5.5, title_line)
            if highlights:
                pdf.set_x(pdf.l_margin)
                pdf.set_font("Helvetica", "", 9.8)
                pdf.set_text_color(51, 65, 85)
                pdf.multi_cell(0, 5, f"* {highlights}")
            pdf.ln(2)
        pdf.ln(2)

    # Experience
    experience = [x for x in (resume_data.get("experience") or []) if isinstance(x, dict) and any(x.values())]
    if experience:
        has_body = True
        section_heading("Experience")
        for exp in experience:
            role = _safe_text(exp.get("role")) or "Role"
            company = _safe_text(exp.get("company"))
            duration = _safe_text(exp.get("duration"))
            highlights = _safe_text(exp.get("highlights"))
            header_txt = f"{role} - {company}" if company else role
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.set_text_color(15, 23, 42)
            pdf.cell(135, 5.5, header_txt, new_x="RIGHT", new_y="TOP")
            pdf.set_font("Helvetica", "", 9.5)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(0, 5.5, duration, new_x="LMARGIN", new_y="NEXT", align="R")
            if highlights:
                pdf.set_x(pdf.l_margin)
                pdf.set_font("Helvetica", "", 9.8)
                pdf.set_text_color(51, 65, 85)
                pdf.multi_cell(0, 5, f"* {highlights}")
            pdf.ln(2)
        pdf.ln(2)

    # Certifications
    certs = _safe_text(resume_data.get("certifications_text"))
    if certs:
        has_body = True
        section_heading("Certifications & Achievements")
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 5.2, certs)

    if not has_body:
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 116, 139)
        pdf.multi_cell(0, 6, "Complete your profile sections in SkillBridge AI Resume Builder to populate your resume.")

    pdf_bytes = bytes(pdf.output())
    return io.BytesIO(pdf_bytes)
