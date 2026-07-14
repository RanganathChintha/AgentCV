from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv(override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_TEMPERATURE = float(os.getenv("GROQ_TEMPERATURE", "0"))
RESUME_PDF_PATH = os.getenv("RESUME_PDF_PATH", "data/input/my_resume.pdf")
RESUME_JSON_PATH = os.getenv("RESUME_JSON_PATH", "data/input/resume.json")
PHASE2_OUTPUT_PATH = os.getenv("PHASE2_OUTPUT_PATH", "data/output/phase2_output.json")
RESUME_HASH_PATH = os.getenv("RESUME_HASH_PATH", "data/input/.resume_hash")
DB_PATH = os.getenv("DB_PATH", "data/langgraph.db")
