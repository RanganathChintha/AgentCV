from __future__ import annotations

import json
from typing import Any

from langchain_core.prompts import ChatPromptTemplate
from schemas.state import ResumeState
from schemas.jd import JDRequirements
from schemas.proposals import (
    ScorerResult,
    RecommenderResult,
    ResumeProposal,
    VerificationResult,
)
from services.llm_factory import get_llm
from services.keyword_scorer import compute_keyword_score, compute_gap_report
from utils import (
    is_undo,
    is_rejection,
    is_approval,
    apply_proposal_to_dict,
    resolve_path,
)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
IMPACT_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
LLM_WEIGHT = 0.6
KEYWORD_WEIGHT = 0.4


# ---------------------------------------------------------------------------
# Node 1: JD Parser  (runs once at entry)
# ---------------------------------------------------------------------------

def jd_parser_node(state: ResumeState) -> dict[str, Any]:
    """Parses the raw JD text into structured requirements."""
    print("\n📋 Parsing job description into structured requirements...")

    llm = get_llm().with_structured_output(JDRequirements)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an expert recruiter and job description analyst.\n\n"
                "Extract structured requirements from the provided job description.\n"
                "Be thorough — capture every skill, keyword, and qualification mentioned.\n"
                "Separate must-have from preferred/bonus skills.\n"
                "For experience_keywords, extract domain phrases like 'REST APIs', "
                "'microservices architecture', 'CI/CD pipelines' — not individual tool names."
            ),
            ("human", "Job Description:\n\n{jd}"),
        ]
    )
    result = (prompt | llm).invoke({"jd": state["jd"]})
    jd_req = result.model_dump()

    print(f"  ✅ Role: {jd_req.get('role_title', 'N/A')}")
    print(f"  ✅ Must-have skills: {len(jd_req.get('must_have_skills', []))}")
    print(f"  ✅ Preferred skills: {len(jd_req.get('preferred_skills', []))}")
    print(f"  ✅ Experience keywords: {len(jd_req.get('experience_keywords', []))}")

    return {"jd_requirements": jd_req}


# ---------------------------------------------------------------------------
# Node 2: Scorer  (runs at start of each cycle)
# ---------------------------------------------------------------------------

def scorer_node(state: ResumeState) -> dict[str, Any]:
    """Scores the resume using both keyword matching and LLM evaluation."""
    print("\n📏 Scoring resume...")

    jd_req = state.get("jd_requirements", {})
    resume = state["current_resume"]

    # 1. Deterministic keyword score
    kw_score = compute_keyword_score(resume, jd_req)
    gap_report = compute_gap_report(resume, jd_req)

    # 2. LLM-based score
    llm = get_llm().with_structured_output(ScorerResult)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an expert ATS and Senior Technical Recruiter.\n\n"
                "INSTRUCTIONS:\n"
                "1. Evaluate the resume against the Job Description.\n"
                "2. Score each dimension out of 10.0.\n"
                "3. Be forgiving with equivalent technologies (e.g. Azure ≈ AWS).\n"
                "4. Provide brief, actionable feedback on the biggest remaining gaps.\n\n"
                "Return your analysis in the required schema."
            ),
            (
                "human",
                "Resume JSON:\n{current_resume}\n\nJob Description:\n{jd}"
            ),
        ]
    )
    llm_result = (prompt | llm).invoke({
        "current_resume": json.dumps(resume, indent=2),
        "jd": state["jd"],
    })

    # 3. Blend scores
    overall = round(LLM_WEIGHT * llm_result.llm_score + KEYWORD_WEIGHT * kw_score, 1)

    print(f"  📊 Keyword Score: {kw_score}/10")
    print(f"  🤖 LLM Score:     {llm_result.llm_score}/10")
    print(f"  ⚖️  Overall Score: {overall}/10")

    return {
        "hard_skills_score": llm_result.hard_skills_score,
        "experience_relevance_score": llm_result.experience_relevance_score,
        "soft_skills_score": llm_result.soft_skills_score,
        "llm_score": llm_result.llm_score,
        "keyword_score": kw_score,
        "overall_score": overall,
        "feedback": llm_result.concise_feedback,
        "gap_report": gap_report,
        "iteration_count": state.get("iteration_count", 0) + 1,
    }


# ---------------------------------------------------------------------------
# Node 3: Recommender  (generates batch of changes)
# ---------------------------------------------------------------------------

def _is_duplicate_of_rejection(change: dict, rejection_history: list[str]) -> bool:
    """Returns True if a recommended change matches something already rejected."""
    target = change.get("target_section", "").lower()
    text = str(change.get("suggested_change", "")).lower()
    for entry in rejection_history:
        entry_lower = entry.lower()
        if target and target in entry_lower:
            return True
        if text and len(text) > 10 and text in entry_lower:
            return True
    return False


def recommender_node(state: ResumeState) -> dict[str, Any]:
    """Generates a prioritized batch of ALL recommended changes."""
    print("\n🔧 Generating recommended changes...")

    rejection_history = list(state.get("rejection_history", []))
    rejections_text = "\n".join(f"- {r}" for r in rejection_history) if rejection_history else "None"

    # Build context from gap report for the LLM
    gap_report = state.get("gap_report", {})
    missing_must = gap_report.get("must_have_skills", {}).get("missing", [])
    missing_pref = gap_report.get("preferred_skills", {}).get("missing", [])
    missing_kw = gap_report.get("experience_keywords", {}).get("missing", [])

    gap_context = (
        f"Missing must-have skills: {', '.join(missing_must) if missing_must else 'None'}\n"
        f"Missing preferred skills: {', '.join(missing_pref) if missing_pref else 'None'}\n"
        f"Missing experience keywords: {', '.join(missing_kw) if missing_kw else 'None'}"
    )

    llm = get_llm().with_structured_output(RecommenderResult)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an expert resume optimization agent.\n\n"
                "Using the ATS feedback, gap analysis, and job description, generate a "
                "prioritized list of ALL changes needed to improve the resume.\n\n"
                "RULES:\n"
                "1. Each change must target a specific JSON path (e.g., 'technical_skills.frameworks', "
                "'experiences[0].responsibilities[0]').\n"
                "2. Assign impact: 'critical' for missing must-have skills, 'high' for experience "
                "bullet rewording, 'medium' for preferred skills, 'low' for phrasing tweaks.\n"
                "3. For 'modify' actions, provide the COMPLETE replacement text, not a fragment.\n"
                "4. Only suggest changes the candidate could realistically claim based on their "
                "existing experience. Do NOT fabricate skills they don't have.\n"
                "5. DO NOT recommend any of these previously rejected changes:\n{rejections}\n\n"
                "Gap Analysis:\n{gap_context}"
            ),
            (
                "human",
                "ATS Feedback:\n{feedback}\n\n"
                "Current Resume JSON:\n{current_resume}\n\n"
                "Job Description:\n{jd}\n\n"
                "Generate the complete list of recommended changes."
            ),
        ]
    )

    result = (prompt | llm).invoke({
        "feedback": state["feedback"],
        "current_resume": json.dumps(state["current_resume"], indent=2),
        "jd": state["jd"],
        "rejections": rejections_text,
        "gap_context": gap_context,
    })

    # Convert to dicts and filter out duplicates of rejected changes
    raw_changes = [c.model_dump() for c in result.recommended_changes]
    filtered = [c for c in raw_changes if not _is_duplicate_of_rejection(c, rejection_history)]

    if len(filtered) < len(raw_changes):
        removed = len(raw_changes) - len(filtered)
        print(f"  ⚠️  Filtered out {removed} previously-rejected recommendation(s).")

    # Sort by impact priority
    filtered.sort(key=lambda c: IMPACT_ORDER.get(c.get("impact", "low"), 3))

    print(f"  ✅ Generated {len(filtered)} change(s)")
    for i, c in enumerate(filtered):
        print(f"     {i+1}. [{c.get('impact', '?').upper()}] {c.get('target_section')} → {c.get('proposed_action')}")

    return {"pending_changes": filtered}


# ---------------------------------------------------------------------------
# Node 4: Proposer  (pops next change from queue — no LLM call)
# ---------------------------------------------------------------------------

def proposer_node(state: ResumeState) -> dict[str, Any]:
    """Pops the next pending change and sets it as the current proposal."""
    pending = list(state.get("pending_changes", []))

    if not pending:
        return {"proposed_change": None, "pending_changes": []}

    next_change = pending.pop(0)

    # Map recommender fields → updater fields
    proposed = {
        "target_section": next_change.get("target_section", ""),
        "proposed_action": next_change.get("proposed_action", "add"),
        "exact_change": next_change.get("suggested_change", ""),
        "rationale": next_change.get("rationale", ""),
        "impact": next_change.get("impact", "medium"),
    }

    return {
        "proposed_change": proposed,
        "pending_changes": pending,
    }


# ---------------------------------------------------------------------------
# Node 5: Updater  (applies changes, handles undo)
# ---------------------------------------------------------------------------

def updater_node(state: ResumeState) -> dict[str, Any]:
    """Applies approved changes, records rejections, handles undo."""
    human_input = state["human_input"].strip()
    proposed = state["proposed_change"]

    if not proposed:
        return {}

    current_resume = json.loads(json.dumps(state["current_resume"]))  # deep copy

    # --- UNDO ---
    if is_undo(human_input):
        change_history = list(state.get("change_history", []))
        if change_history:
            last = change_history.pop()
            # Restore previous value
            path = last["path"]
            before_val = last["before"]
            restore_proposal = {
                "target_section": path,
                "proposed_action": "modify",
                "exact_change": before_val,
            }
            apply_proposal_to_dict(current_resume, restore_proposal)
            print(f"[Updater] ⏪ Undid last change to '{path}'.")
        else:
            print("[Updater] Nothing to undo.")

        # Put current proposal back in pending so user sees it again
        pending = list(state.get("pending_changes", []))
        restored_change = {
            "target_section": proposed.get("target_section"),
            "proposed_action": proposed.get("proposed_action"),
            "suggested_change": proposed.get("exact_change"),
            "rationale": proposed.get("rationale"),
            "impact": proposed.get("impact", "medium"),
        }
        pending.insert(0, restored_change)

        return {
            "current_resume": current_resume,
            "change_history": change_history,
            "pending_changes": pending,
        }

    # --- REJECTION ---
    if is_rejection(human_input):
        print("[Updater] User rejected the change. Skipping.")
        old_history = list(state.get("rejection_history", []))
        rejection_key = (
            f"target={proposed.get('target_section')} | "
            f"action={proposed.get('proposed_action')} | "
            f"change={proposed.get('exact_change')}"
        )
        return {
            "current_resume": current_resume,
            "rejection_history": old_history + [rejection_key],
        }

    # --- APPROVAL ---
    if is_approval(human_input) or not human_input:
        print("[Updater] User approved the change. Applying programmatically.")

        # Record before value for undo
        path = proposed.get("target_section", "")
        before_value = resolve_path(current_resume, path)
        # Deep copy the before value so it's not affected by the mutation
        before_value = json.loads(json.dumps(before_value)) if before_value is not None else None

        apply_proposal_to_dict(current_resume, proposed)

        after_value = resolve_path(current_resume, path)

        change_history = list(state.get("change_history", []))
        change_history.append({
            "path": path,
            "before": before_value,
            "after": after_value,
        })

        return {
            "current_resume": current_resume,
            "change_history": change_history,
        }

    # --- REVISION ---
    print("[Updater] User requested revision. Refining proposal via LLM.")
    llm = get_llm().with_structured_output(ResumeProposal)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a precise resume editing tool. The user has requested a revision to a "
                "proposed change. Review the original proposal and the user's feedback, then output "
                "a refined ResumeProposal.\n"
                "For technical skills, specify the subfield (e.g. 'technical_skills.frameworks')."
            ),
            (
                "human",
                "Original Proposal:\n{proposed_change}\n\n"
                "User Feedback:\n{human_input}\n\n"
                "Output the refined ResumeProposal."
            ),
        ]
    )

    try:
        refined = (prompt | llm).invoke({
            "proposed_change": json.dumps(proposed, indent=2),
            "human_input": human_input,
        })
        refined_dict = refined.model_dump()
        print(f"[Updater] Refined proposal: {refined_dict}")

        path = refined_dict.get("target_section", proposed.get("target_section", ""))
        before_value = resolve_path(current_resume, path)
        before_value = json.loads(json.dumps(before_value)) if before_value is not None else None

        apply_proposal_to_dict(current_resume, refined_dict)

        after_value = resolve_path(current_resume, path)
        change_history = list(state.get("change_history", []))
        change_history.append({"path": path, "before": before_value, "after": after_value})

        return {
            "current_resume": current_resume,
            "change_history": change_history,
        }
    except Exception as e:
        print(f"[Updater] Error refining: {e}. Applying original.")
        apply_proposal_to_dict(current_resume, proposed)
        return {"current_resume": current_resume}


# ---------------------------------------------------------------------------
# Node 6: Verifier  (hallucination check)
# ---------------------------------------------------------------------------

def verifier_node(state: ResumeState) -> dict[str, Any]:
    """Checks the updated resume for fabricated facts."""
    print("\n🔍 Verifying for hallucinations...")
    llm = get_llm().with_structured_output(VerificationResult)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an honesty checker. Compare the original resume with the updated resume. "
                "Flag any new skills, experiences, or claims that are completely fabricated and "
                "not supported by the original. Tailoring existing content is fine, but inventing "
                "new facts is not."
            ),
            (
                "human",
                "Original resume JSON:\n{original_resume}\n\n"
                "Updated resume JSON:\n{current_resume}\n\n"
                "Determine if there are hallucinations."
            ),
        ]
    )
    result = (prompt | llm).invoke({
        "original_resume": json.dumps(state["original_resume"], indent=2),
        "current_resume": json.dumps(state["current_resume"], indent=2),
    })

    if result.has_hallucinations:
        print(f"  ⚠️  Found {len(result.flagged_issues)} issue(s)")
        return {"hallucination_warnings": result.flagged_issues}
    print("  ✅ No hallucinations detected")
    return {"hallucination_warnings": []}
