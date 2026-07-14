from __future__ import annotations

from langchain_groq import ChatGroq
from config import GROQ_API_KEY, GROQ_MODEL, GROQ_TEMPERATURE

def get_llm() -> ChatGroq:
    """
    Returns a configured instance of ChatGroq.
    """
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=GROQ_TEMPERATURE,
        max_retries=5,
        max_tokens=8192,
    )
