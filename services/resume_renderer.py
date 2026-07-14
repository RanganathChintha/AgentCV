from __future__ import annotations

from typing import Any


def render_resume_markdown(resume: dict[str, Any]) -> str:
    """Convert a structured resume JSON dict into a clean Markdown document."""
    lines: list[str] = []

    # --- Header ---
    name = resume.get("full_name") or resume.get("name") or "Resume"
    lines.append(f"# {name}")

    contact_parts: list[str] = []
    if resume.get("email"):
        contact_parts.append(f"📧 {resume['email']}")
    if resume.get("phone"):
        contact_parts.append(f"📱 {resume['phone']}")
    if resume.get("location"):
        contact_parts.append(f"📍 {resume['location']}")
    if resume.get("linkedin"):
        contact_parts.append(f"[LinkedIn]({resume['linkedin']})")
    if resume.get("github"):
        contact_parts.append(f"[GitHub]({resume['github']})")
    if resume.get("website"):
        contact_parts.append(f"[Website]({resume['website']})")
    if contact_parts:
        lines.append(" | ".join(contact_parts))

    if resume.get("headline"):
        lines.append(f"\n**{resume['headline']}**")

    # --- Summary ---
    if resume.get("summary"):
        lines.append("\n## Professional Summary")
        lines.append(resume["summary"])

    # --- Technical Skills ---
    ts = resume.get("technical_skills")
    if ts and isinstance(ts, dict):
        lines.append("\n## Technical Skills")
        skill_labels = {
            "languages": "Languages",
            "frameworks": "Frameworks",
            "ai_ml": "AI / ML",
            "ml_libraries": "ML Libraries",
            "backend_apis": "Backend & APIs",
            "databases_retrieval": "Databases & Retrieval",
            "libraries": "Libraries",
            "databases": "Databases",
            "tools": "Tools",
            "core_cs": "Core CS",
        }
        for key, label in skill_labels.items():
            items = ts.get(key, [])
            if items:
                lines.append(f"- **{label}:** {', '.join(items)}")

    # --- Experience ---
    experiences = resume.get("experiences") or resume.get("experience") or []
    if experiences:
        lines.append("\n## Experience")
        for exp in experiences:
            title = exp.get("job_title") or exp.get("title", "Role")
            company = exp.get("company", "")
            location = exp.get("location", "")
            start = exp.get("start_date") or exp.get("startDate") or ""
            end = exp.get("end_date") or exp.get("endDate") or ""

            date_str = f"{start} – {end}" if start or end else ""
            loc_str = f" | {location}" if location else ""
            lines.append(f"\n### {title} — {company}")
            if date_str or loc_str:
                lines.append(f"*{date_str}{loc_str}*")

            for resp in exp.get("responsibilities") or []:
                lines.append(f"- {resp}")
            for ach in exp.get("achievements") or []:
                lines.append(f"- 🏆 {ach}")

    # --- Education ---
    educations = resume.get("educations") or resume.get("education") or []
    if educations:
        lines.append("\n## Education")
        for edu in educations:
            degree = edu.get("degree", "")
            field = edu.get("field_of_study", "")
            institution = edu.get("institution", "")
            gpa = edu.get("grade") or edu.get("gpa") or ""
            start = edu.get("start_date") or edu.get("startDate") or ""
            end = edu.get("end_date") or edu.get("endDate") or ""

            degree_str = f"{degree} in {field}" if field else degree
            date_str = f" ({start} – {end})" if start or end else ""
            lines.append(f"\n### {degree_str} — {institution}{date_str}")
            if gpa:
                lines.append(f"*GPA: {gpa}*")
            for ach in edu.get("achievements") or []:
                lines.append(f"- {ach}")
            for course in edu.get("coursework") or []:
                lines.append(f"- 📚 {course}")

    # --- Projects ---
    projects = resume.get("projects") or []
    if projects:
        lines.append("\n## Projects")
        for proj in projects:
            name = proj.get("name", "Project")
            techs = proj.get("technologies") or []
            desc = proj.get("description") or ""
            start = proj.get("start_date") or ""
            end = proj.get("end_date") or ""

            date_str = f" ({start} – {end})" if start or end else ""
            lines.append(f"\n### {name}{date_str}")
            if techs:
                lines.append(f"**Tech:** {', '.join(techs)}")
            if desc:
                lines.append(desc)
            for resp in proj.get("responsibilities") or []:
                lines.append(f"- {resp}")
            for outcome in proj.get("outcomes") or []:
                lines.append(f"- ✅ {outcome}")

    # --- Certifications ---
    certs = resume.get("certifications") or []
    if certs:
        lines.append("\n## Certifications")
        for cert in certs:
            lines.append(f"- {cert}")

    # --- Awards ---
    awards = resume.get("awards") or resume.get("achievements") or []
    if awards:
        lines.append("\n## Awards & Achievements")
        for award in awards:
            lines.append(f"- 🏆 {award}")

    lines.append("")
    return "\n".join(lines)
