from __future__ import annotations

import json
import re
from typing import Any


def _normalize(term: str) -> str:
    """Normalize a skill/keyword for fuzzy matching.

    Handles common variations like ReactJS/React.js/React,
    PostgreSQL/Postgres, JavaScript/JS, etc.
    """
    t = term.lower().strip()
    # Remove dots, dashes, and common suffixes
    t = t.replace(".", "").replace("-", "").replace("_", "")
    # Common normalizations
    aliases = {
        "reactjs": "react",
        "nodejs": "node",
        "postgresql": "postgres",
        "javascript": "js",
        "typescript": "ts",
        "amazonwebservices": "aws",
        "googlecloudplatform": "gcp",
        "microsoftazure": "azure",
        "mongodb": "mongo",
        "kubernetes": "k8s",
        "cicd": "cicd",
        "ci/cd": "cicd",
    }
    return aliases.get(t, t)


def _term_in_text(term: str, text: str) -> bool:
    """Check if a normalized term appears in normalized text."""
    norm_term = _normalize(term)
    norm_text = text.lower().replace(".", "").replace("-", "").replace("_", "")
    # Use word boundary matching for short terms to avoid false positives
    if len(norm_term) <= 3:
        return bool(re.search(rf"\b{re.escape(norm_term)}\b", norm_text))
    return norm_term in norm_text


def compute_gap_report(resume_json: dict[str, Any], jd_requirements: dict[str, Any]) -> dict[str, Any]:
    """Compare resume against JD requirements and produce a detailed gap report.

    Returns a dict with matched/missing for each category.
    """
    resume_text = json.dumps(resume_json, ensure_ascii=False).lower()

    report: dict[str, Any] = {}

    for category in ["must_have_skills", "preferred_skills", "experience_keywords", "soft_skills"]:
        items = jd_requirements.get(category, [])
        matched = [item for item in items if _term_in_text(item, resume_text)]
        missing = [item for item in items if not _term_in_text(item, resume_text)]
        report[category] = {
            "matched": matched,
            "missing": missing,
            "total": len(items),
            "coverage": round(len(matched) / max(len(items), 1) * 100, 1),
        }

    return report


def compute_keyword_score(resume_json: dict[str, Any], jd_requirements: dict[str, Any]) -> float:
    """Compute a deterministic keyword-match score (0-10).

    Weights: must-have (60%), experience keywords (25%), preferred (15%).
    """
    report = compute_gap_report(resume_json, jd_requirements)

    must_coverage = report.get("must_have_skills", {}).get("coverage", 0) / 100
    keyword_coverage = report.get("experience_keywords", {}).get("coverage", 0) / 100
    preferred_coverage = report.get("preferred_skills", {}).get("coverage", 0) / 100

    score = (0.60 * must_coverage + 0.25 * keyword_coverage + 0.15 * preferred_coverage) * 10
    return round(score, 1)


def format_gap_report(gap_report: dict[str, Any]) -> str:
    """Format the gap report for console display."""
    lines = []
    lines.append("")
    lines.append("=" * 56)
    lines.append("        📊 GAP ANALYSIS: Resume vs Job Description")
    lines.append("=" * 56)

    category_labels = {
        "must_have_skills": "MUST-HAVE SKILLS",
        "preferred_skills": "PREFERRED SKILLS",
        "experience_keywords": "EXPERIENCE KEYWORDS",
        "soft_skills": "SOFT SKILLS",
    }

    for key, label in category_labels.items():
        data = gap_report.get(key, {})
        matched = data.get("matched", [])
        missing = data.get("missing", [])
        coverage = data.get("coverage", 0)
        total = data.get("total", 0)

        if total == 0:
            continue

        lines.append(f"\n  {label} ({len(matched)}/{total} — {coverage}%)")
        lines.append("  " + "-" * 40)

        for item in matched:
            lines.append(f"    ✅ {item}")
        for item in missing:
            lines.append(f"    ❌ {item}")

    lines.append("")
    lines.append("=" * 56)
    return "\n".join(lines)
