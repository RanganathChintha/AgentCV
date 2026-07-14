from __future__ import annotations

import json
from uuid import uuid4
from pathlib import Path

from config import (
    RESUME_PDF_PATH,
    RESUME_JSON_PATH,
    PHASE2_OUTPUT_PATH,
    RESUME_HASH_PATH,
)
from utils import check_and_update_hash, load_json_file, save_json_file, resolve_path
from services.pdf_extractor import extract_text_from_pdf
from services.llm_parser import parse_resume_from_text
from services.keyword_scorer import format_gap_report
from services.resume_renderer import render_resume_markdown
from workflow.graph import graph


# ---------------------------------------------------------------------------
# Phase 1: PDF Parsing
# ---------------------------------------------------------------------------

def process_phase1() -> dict:
    """Handles PDF extraction and parsing."""
    print("Checking if resume needs to be parsed...")
    needs_parsing = check_and_update_hash(RESUME_PDF_PATH, RESUME_HASH_PATH)

    if not needs_parsing and Path(RESUME_JSON_PATH).exists():
        print("No changes in PDF detected. Loading cached resume.json.")
        return load_json_file(RESUME_JSON_PATH)

    print("Parsing new or modified resume PDF...")
    text = extract_text_from_pdf(RESUME_PDF_PATH)
    resume = parse_resume_from_text(text)

    resume_dict = resume.model_dump()
    save_json_file(RESUME_JSON_PATH, resume_dict)
    print(f"Saved parsed resume JSON to {RESUME_JSON_PATH}")
    return resume_dict


# ---------------------------------------------------------------------------
# Display Helpers
# ---------------------------------------------------------------------------

def display_gap_analysis(values: dict) -> None:
    """Display the gap analysis report from state."""
    gap_report = values.get("gap_report")
    if gap_report:
        print(format_gap_report(gap_report))


def display_scores(values: dict) -> None:
    """Display the score breakdown."""
    iteration = values.get("iteration_count", 0)
    kw = values.get("keyword_score", 0)
    llm = values.get("llm_score", 0)
    overall = values.get("overall_score", 0)

    print(f"\n{'='*56}")
    print(f"  Evaluation Cycle: {iteration}/3")
    print(f"  Keyword Score: {kw}/10 | LLM Score: {llm}/10")
    print(f"  Overall Score: {overall}/10  (target: 8.0)")
    print(f"{'='*56}")


def display_proposal(proposed_change: dict, pending_count: int, current_resume: dict) -> None:
    """Display a single proposed change with before/after preview."""
    impact = proposed_change.get("impact", "medium").upper()
    target = proposed_change.get("target_section", "")
    action = proposed_change.get("proposed_action", "")
    change = proposed_change.get("exact_change", "")
    rationale = proposed_change.get("rationale", "")

    print(f"\n--- Change [{impact}] ({pending_count} more remaining) ---")
    print(f"  Target:    {target}")
    print(f"  Action:    {action}")

    # Before/After preview for modify actions
    if action == "modify":
        current_value = resolve_path(current_resume, target)
        if current_value is not None:
            # Truncate long values for display
            before_str = str(current_value)
            if len(before_str) > 200:
                before_str = before_str[:200] + "..."
            print(f"  BEFORE:    {before_str}")
    
    change_str = str(change)
    if len(change_str) > 200:
        change_str = change_str[:200] + "..."
    print(f"  {'AFTER' if action == 'modify' else 'CHANGE'}:     {change_str}")
    print(f"  Rationale: {rationale}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    # Phase 1: Ensure we have the parsed resume
    current_resume = process_phase1()

    # Phase 2: Tailoring with LangGraph
    print("\n" + "=" * 56)
    print("     🎯 PHASE 2: AI-Powered Resume Tailoring")
    print("=" * 56)
    jd = input("\nPaste the job description:\n")

    thread_id = f"phase-2-{uuid4().hex}"
    thread_config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "original_resume": current_resume,
        "current_resume": current_resume,
        "jd": jd,
        "jd_requirements": {},
        "hard_skills_score": 0.0,
        "experience_relevance_score": 0.0,
        "soft_skills_score": 0.0,
        "llm_score": 0.0,
        "keyword_score": 0.0,
        "overall_score": 0.0,
        "feedback": "",
        "gap_report": {},
        "hallucination_warnings": [],
        "pending_changes": [],
        "proposed_change": None,
        "human_input": "",
        "rejection_history": [],
        "change_history": [],
        "iteration_count": 0,
    }

    print("\n🚀 Starting pipeline: JD Parsing → Scoring → Gap Analysis → Recommendations...")
    graph.invoke(initial_state, config=thread_config)

    # Track whether we've shown the gap report for the current cycle
    last_shown_iteration = 0

    # Polling loop for human-in-the-loop
    while True:
        state_snapshot = graph.get_state(thread_config)

        # Check if we reached the end
        if not state_snapshot.next:
            break

        # Interrupted before updater_node — show proposal to user
        if "updater_node" in state_snapshot.next:
            values = state_snapshot.values
            proposed_change = values.get("proposed_change")
            pending_count = len(values.get("pending_changes", []))
            current_iteration = values.get("iteration_count", 0)

            # Show gap analysis & scores at the start of each new cycle
            if current_iteration > last_shown_iteration:
                display_scores(values)
                display_gap_analysis(values)
                print(f"\nFeedback: {values.get('feedback', '')}")
                last_shown_iteration = current_iteration

            # Show hallucination warnings if any
            warnings = values.get("hallucination_warnings", [])
            if warnings:
                print("\n🚨 HALLUCINATION WARNINGS 🚨")
                for w in warnings:
                    print(f"  - {w}")

            # Show the proposed change
            if proposed_change:
                display_proposal(
                    proposed_change,
                    pending_count,
                    values.get("current_resume", {}),
                )

            # Get user input
            change_history = values.get("change_history", [])
            undo_hint = " | undo" if change_history else ""
            human_input = input(f"\n  [approve / decline / revise{undo_hint}]: ")

            # Update state and resume execution
            graph.update_state(thread_config, {"human_input": human_input})
            print("\n  Processing...")
            graph.invoke(None, config=thread_config)

    # --- Finished ---
    final_state = graph.get_state(thread_config).values
    final_resume = final_state.get("current_resume", {})

    # Save JSON output
    json_path = save_json_file(PHASE2_OUTPUT_PATH, final_resume)

    # Save Markdown output
    md_content = render_resume_markdown(final_resume)
    md_path = Path(PHASE2_OUTPUT_PATH).with_suffix(".md")
    md_path.write_text(md_content, encoding="utf-8")

    # Final summary
    print(f"\n{'='*56}")
    print(f"  ✅ TAILORING COMPLETE")
    print(f"{'='*56}")
    print(f"  Final Score:    {final_state.get('overall_score')}/10")
    print(f"    Keyword:      {final_state.get('keyword_score')}/10")
    print(f"    LLM:          {final_state.get('llm_score')}/10")
    print(f"  Iterations:     {final_state.get('iteration_count')}/3")
    print(f"  Changes Made:   {len(final_state.get('change_history', []))}")
    print(f"  Changes Rejected: {len(final_state.get('rejection_history', []))}")
    print(f"\n  Saved to:")
    print(f"    JSON:     {json_path}")
    print(f"    Markdown: {md_path}")
    print(f"{'='*56}")


if __name__ == "__main__":
    main()
