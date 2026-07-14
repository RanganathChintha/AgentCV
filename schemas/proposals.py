from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class RecommendedChange(BaseModel):
    """A single structured change recommendation from the recommender."""
    model_config = ConfigDict(extra="forbid")

    impact: Literal["critical", "high", "medium", "low"] = Field(
        description="How much this change would improve ATS alignment. "
                    "'critical' = must-have skill completely missing, "
                    "'high' = experience bullet needs JD keywords, "
                    "'medium' = preferred skill or minor gap, "
                    "'low' = phrasing improvement."
    )
    target_section: str = Field(
        description="The section or JSON path to modify, e.g., 'technical_skills.frameworks', "
                    "'experiences[0].responsibilities[0]'. For technical skills, always specify the "
                    "subfield, never just 'technical_skills'."
    )
    proposed_action: Literal["add", "modify", "delete"] = Field(
        description="The action to perform on the target section."
    )
    suggested_change: str | list[str] = Field(
        description="The exact text or list to add/replace. If action is 'modify', provide the "
                    "COMPLETE replacement string, not a partial snippet."
    )
    rationale: str = Field(
        description="A short explanation of why this change improves the ATS score."
    )


class ScorerResult(BaseModel):
    """Structured output from the scorer node (LLM-based evaluation)."""
    model_config = ConfigDict(extra="forbid")

    hard_skills_score: float = Field(ge=0, le=10, description="Score for hard skills match.")
    experience_relevance_score: float = Field(ge=0, le=10, description="Score for experience relevance.")
    soft_skills_score: float = Field(ge=0, le=10, description="Score for soft skills and leadership.")
    llm_score: float = Field(ge=0, le=10, description="Overall LLM-based ATS fit score.")
    concise_feedback: str = Field(description="Brief summary of the resume's alignment with the JD.")


class RecommenderResult(BaseModel):
    """Structured output from the recommender node."""
    model_config = ConfigDict(extra="forbid")

    recommended_changes: list[RecommendedChange] = Field(
        description="A list of ALL recommended changes across the entire resume to improve ATS "
                    "alignment, ordered by impact (critical first). Each change must target a "
                    "specific section with a concrete action."
    )


class ResumeProposal(BaseModel):
    """Used by the updater when the user requests a revision to a proposed change."""
    model_config = ConfigDict(extra="forbid")

    target_section: str = Field(
        description="The section or path to modify. If modifying a specific list item, "
                    "include the index, e.g., 'experiences[0].responsibilities[0]'."
    )
    proposed_action: Literal["add", "modify", "delete"] = Field(
        description="The action to perform."
    )
    exact_change: str | list[str] = Field(
        description="The exact text, list, or data to add or replace. If action is 'modify', "
                    "provide the COMPLETE replacement string."
    )
    rationale: str = Field(description="Why this change improves the ATS score.")


class VerificationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    has_hallucinations: bool = Field(
        description="True if the updated resume contains fabricated facts not present in the original."
    )
    flagged_issues: list[str] = Field(
        description="List of flagged issues or fabricated facts. Empty if none."
    )
