from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from schemas.resume import Resume
from services.llm_factory import get_llm


SYSTEM_PROMPT = """You are an ATS resume parsing engine.
Extract only information that is explicitly supported by the provided resume text.
Return a single structured object that matches the Resume schema exactly.
Do not invent, infer, normalize, or hallucinate missing details.
Keep date strings in the same format they appear in the resume.
For project entries, capture the technologies, tools, responsibilities, and outcomes when they are explicitly stated.
If a field is missing, use null for scalar fields and an empty list for list fields.
All list-valued fields must be JSON arrays of plain strings or objects that match the schema exactly.
For awards and certifications, return plain strings only, not nested objects.
"""


def parse_resume_from_text(raw_text: str) -> Resume:
    llm = get_llm()
    structured_llm = llm.with_structured_output(Resume, method="json_mode")

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Resume text:\n\n{text}"),
        ]
    )

    chain = prompt | structured_llm
    return chain.invoke({"text": raw_text})
