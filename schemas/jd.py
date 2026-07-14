from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class JDRequirements(BaseModel):
    """Structured requirements extracted from a Job Description."""
    model_config = ConfigDict(extra="forbid")

    role_title: str = Field(
        description="The job title or role name from the JD."
    )
    must_have_skills: list[str] = Field(
        description="Technical skills, tools, frameworks, and languages explicitly required "
                    "in the JD. These are non-negotiable requirements. "
                    "Each item should be a single skill or technology name."
    )
    preferred_skills: list[str] = Field(
        description="Skills listed as 'nice-to-have', 'preferred', or 'bonus'. "
                    "Each item should be a single skill or technology name."
    )
    experience_keywords: list[str] = Field(
        description="Key domain-specific terms and action phrases from the JD that "
                    "describe desired experience areas (e.g., 'REST APIs', 'microservices', "
                    "'CI/CD pipelines', 'agile methodology'). NOT individual skills."
    )
    soft_skills: list[str] = Field(
        description="Soft skills, leadership qualities, or personality traits mentioned "
                    "(e.g., 'team player', 'communication', 'problem-solving')."
    )
    min_experience_years: int | None = Field(
        default=None,
        description="Minimum years of experience required, or null if not specified."
    )
    education_requirements: str | None = Field(
        default=None,
        description="Education requirement (e.g., 'B.S. in Computer Science'), "
                    "or null if not specified."
    )
