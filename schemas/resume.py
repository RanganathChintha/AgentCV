from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

class TechnicalSkills(BaseModel):
    model_config = ConfigDict(extra="forbid")

    languages: list[str] = Field(
        default_factory=list,
        description="Programming languages explicitly listed in the technical skills section."
    )
    frameworks: list[str] = Field(
        default_factory=list,
        description="Frameworks explicitly listed in the technical skills section."
    )
    ai_ml: list[str] = Field(
        default_factory=list,
        alias="aiMl",
        description="AI and machine learning skill group explicitly listed in the technical skills section."
    )
    ml_libraries: list[str] = Field(
        default_factory=list,
        alias="mlLibraries",
        description="Machine learning libraries explicitly listed in the technical skills section."
    )
    backend_apis: list[str] = Field(
        default_factory=list,
        alias="backendApis",
        description="Backend and API skills explicitly listed in the technical skills section."
    )
    databases_retrieval: list[str] = Field(
        default_factory=list,
        alias="databasesRetrieval",
        description="Databases and retrieval-related skills explicitly listed in the technical skills section."
    )
    libraries: list[str] = Field(
        default_factory=list,
        description="Libraries, packages, or SDKs explicitly listed in the technical skills section."
    )
    databases: list[str] = Field(
        default_factory=list,
        description="Databases, vector stores, or data stores explicitly listed in the technical skills section."
    )
    tools: list[str] = Field(
        default_factory=list,
        description="Developer tools, editors, version control systems, or productivity tools explicitly listed in the technical skills section."
    )
    core_cs: list[str] = Field(
        default_factory=list,
        alias="coreCs",
        description="Core computer science topics explicitly listed in the technical skills section."
    )


class Experience(BaseModel):
    model_config = ConfigDict(extra="forbid")

    job_title: str = Field(
        alias="title",
        description="The exact job title or role held by the candidate, such as Software Engineer, Data Analyst, or Product Manager. Extract the title as written on the resume without inventing or normalizing it."
    )
    company: str = Field(
        description="The employer, client, or organization where the experience took place. Include the official company name exactly as it appears in the resume."
    )
    location: str | None = Field(
        default=None,
        description="The city, state, region, or country associated with the role if it is explicitly stated. Use null when no location is provided."
    )
    start_date: str | None = Field(
        default=None,
        alias="startDate",
        description="The start date for this role exactly as written in the resume, typically in formats like MMM YYYY, Month YYYY, YYYY, or MM/YYYY. Preserve the original format instead of converting it."
    )
    end_date: str | None = Field(
        default=None,
        alias="endDate",
        description="The end date for this role exactly as written in the resume. Use 'Present' or 'Current' only if the resume explicitly says the role is ongoing. Otherwise preserve the original date format."
    )
    is_current: bool = Field(
        default=False,
        description="True when the resume explicitly indicates that this is the candidate's current or ongoing role; otherwise false."
    )
    summary: str | None = Field(
        default=None,
        description="A concise factual summary of the role responsibilities and scope, based only on the resume text. Do not add anything that is not supported by the source."
    )
    responsibilities: list[str] | None = Field(
        default=None,
        description="A list of individual responsibility or duty statements extracted from bullet points or prose under the role. Keep each item atomic and faithful to the resume wording."
    )
    achievements: list[str] | None = Field(
        default=None,
        description="A list of measurable outcomes, accomplishments, promotions, awards, or impact statements tied to the role. Include metrics, percentages, dollar amounts, or other evidence when present."
    )
    technologies: list[str] | None = Field(
        default=None,
        description="A list of programming languages, frameworks, platforms, databases, cloud services, tools, and other technical technologies explicitly mentioned in relation to this experience."
    )


class Education(BaseModel):
    model_config = ConfigDict(extra="forbid")

    institution: str = Field(
        description="The name of the school, university, college, bootcamp, or training institution exactly as written on the resume."
    )
    degree: str = Field(
        description="The degree, diploma, certificate, or credential earned or pursued, such as B.S., M.S., PhD, MBA, or Bootcamp Certificate."
    )
    field_of_study: str | None = Field(
        default=None,
        description="The academic major, concentration, specialization, or subject area if explicitly stated. Use null when the resume does not provide one."
    )
    location: str | None = Field(
        default=None,
        description="The location of the institution if explicitly provided in the resume. Use null when missing."
    )
    grade: str | None = Field(
        default=None,
        alias="gpa",
        description="The GPA, score, class rank, honors classification, or other grade-related result if explicitly stated."
    )
    achievements: list[str] | None = Field(
        default=None,
        description="Awards, honors, distinctions, thesis topics, leadership roles, or other notable educational achievements explicitly listed."
    )
    coursework: list[str] | None = Field(
        default=None,
        description="Relevant coursework, modules, subjects, or academic topics explicitly listed in the education section."
    )
    start_date: str | None = Field(
        default=None,
        alias="startDate",
        description="The start date or start year for the education entry, preserving the original format from the resume."
    )
    end_date: str | None = Field(
        default=None,
        alias="endDate",
        description="The graduation date, completion date, or expected completion date exactly as written in the resume."
    )


class Project(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        description="The project name or title exactly as shown in the resume."
    )
    description: str | None = Field(
        default=None,
        description="A short factual description of what the project did, what problem it solved, or what it was built to accomplish. Use only details supported by the resume."
    )
    year: str | None = Field(
        default=None,
        description="A project year or year label if the resume provides a year instead of a date range. Preserve the original format."
    )
    start_date: str | None = Field(
        default=None,
        description="The project start date exactly as written, preserving the source format when present."
    )
    end_date: str | None = Field(
        default=None,
        description="The project end date exactly as written. Use 'Present' only if the resume explicitly marks the project as ongoing."
    )
    url: str | None = Field(
        default=None,
        description="A live project URL, demo link, portfolio link, or deployed application link if explicitly listed."
    )
    repository: str | None = Field(
        default=None,
        description="A source control or code repository link such as GitHub, GitLab, or Bitbucket if explicitly listed."
    )
    technologies: list[str] | None = Field(
        default=None,
        description="Programming languages, frameworks, libraries, databases, cloud services, APIs, and infrastructure tools used to build the project. Extract every technical tool explicitly mentioned."
    )
    tools: list[str] | None = Field(
        default=None,
        description="Non-code tools, workflow tools, design tools, analytics tools, testing tools, deployment tools, or productivity tools explicitly associated with the project."
    )
    responsibilities: list[str] | None = Field(
        default=None,
        description="Individual tasks, implementation details, or contributions the candidate made on the project. Keep each item narrow and resume-faithful."
    )
    outcomes: list[str] | None = Field(
        default=None,
        description="Measured or qualitative outcomes of the project, such as improved performance, automation, adoption, revenue impact, or other results stated in the resume."
    )


class Skill(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        description="The skill name exactly as expressed in the resume, such as Python, SQL, React, AWS, communication, leadership, or machine learning."
    )
    category: str | None = Field(
        default=None,
        description="An optional grouping for the skill such as programming language, framework, database, cloud platform, methodology, soft skill, or tool when that grouping is clear from the resume."
    )
    proficiency: str | None = Field(
        default=None,
        description="Any explicit proficiency wording such as beginner, intermediate, advanced, expert, proficient, familiar, or years of experience. Use null if not stated."
    )
    keywords: list[str] | None = Field(
        default=None,
        description="Related keywords, synonyms, or closely associated terms that appear alongside the skill in the resume."
    )


class Resume(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str | None = Field(
        default=None,
        alias="name",
        description="The candidate's full name exactly as it appears in the resume header or profile section. Use null if the name is not present."
    )
    headline: str | None = Field(
        default=None,
        description="A professional headline, title, or role summary shown near the top of the resume, such as 'Senior Data Engineer' or 'Software Developer'."
    )
    summary: str | None = Field(
        default=None,
        description="A short professional summary, profile statement, or objective extracted from the resume if present."
    )
    email: str | None = Field(
        default=None,
        description="The candidate's email address exactly as written in the resume. Use null if absent."
    )
    phone: str | None = Field(
        default=None,
        description="The candidate's phone number exactly as written in the resume, preserving the original punctuation and formatting."
    )
    location: str | None = Field(
        default=None,
        description="The candidate's current location, city, state, region, or country if explicitly listed in the resume header or contact section."
    )
    linkedin: str | None = Field(
        default=None,
        description="A LinkedIn profile URL or username if explicitly listed in the resume."
    )
    github: str | None = Field(
        default=None,
        description="A GitHub profile URL or username if explicitly listed in the resume."
    )
    website: str | None = Field(
        default=None,
        description="A personal website, portfolio site, blog, or online profile URL if explicitly listed."
    )
    experiences: list[Experience] | None = Field(
        default=None,
        alias="experience",
        description="All professional work experiences, internships, contracts, fellowships, or similar roles extracted from the resume in reverse-chronological order when possible."
    )
    educations: list[Education] | None = Field(
        default=None,
        alias="education",
        description="All education entries including degrees, diplomas, certificates, bootcamps, and academic programs."
    )
    projects: list[Project] | None = Field(
        default=None,
        description="All projects, capstone work, side projects, research projects, portfolio projects, or freelance builds mentioned in the resume."
    )
    skills: list[Skill] | None = Field(
        default=None,
        description="All skills extracted from the resume, including technical and non-technical skills, deduplicated where practical."
    )
    technical_skills: TechnicalSkills | None = Field(
        default=None,
        alias="technicalSkills",
        description="Grouped technical skills as a category-based object when the resume provides them in section form."
    )
    certifications: list[str] | None = Field(
        default=None,
        description="Certification names, licenses, registrations, or credentials explicitly listed outside the education section."
    )
    awards: list[str] | None = Field(
        default=None,
        alias="achievements",
        description="Awards, honors, recognitions, scholarships, or distinctions explicitly mentioned in the resume."
    )
