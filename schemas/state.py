from __future__ import annotations

from typing import TypedDict, Any


class ResumeState(TypedDict):
    original_resume: dict[str, Any]
    current_resume: dict[str, Any]
    jd: str

    # Parsed JD requirements (set once by jd_parser_node)
    jd_requirements: dict[str, Any]

    # Scores
    hard_skills_score: float
    experience_relevance_score: float
    soft_skills_score: float
    llm_score: float
    keyword_score: float
    overall_score: float  # weighted blend of llm_score + keyword_score
    feedback: str

    # Gap analysis report
    gap_report: dict[str, Any]

    # Hallucination warnings
    hallucination_warnings: list[str]

    # Batch of changes from the recommender (consumed one-by-one by proposer)
    pending_changes: list[dict[str, Any]]

    # The single change currently being shown to the user
    proposed_change: dict[str, Any] | None
    human_input: str

    # Tracking
    rejection_history: list[str]
    change_history: list[dict[str, Any]]  # for undo: [{path, before, after}, ...]
    iteration_count: int  # counts scorer cycles (max 3)
