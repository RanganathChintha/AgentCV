from __future__ import annotations

import json
import hashlib
import re
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# File I/O
# ---------------------------------------------------------------------------

def load_json_file(file_path: str) -> dict[str, Any]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_json_file(file_path: str, data: Any) -> Path:
    path = Path(file_path)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True), encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Hashing (for change detection on resume PDF)
# ---------------------------------------------------------------------------

def get_file_hash(file_path: str) -> str:
    """Returns the SHA256 hash of the given file."""
    path = Path(file_path)
    if not path.exists():
        return ""
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def check_and_update_hash(file_path: str, hash_path: str) -> bool:
    """Returns True if the file has changed since the last stored hash."""
    current_hash = get_file_hash(file_path)
    if not current_hash:
        return False
    stored_hash = ""
    hash_file = Path(hash_path)
    if hash_file.exists():
        stored_hash = hash_file.read_text(encoding="utf-8").strip()
    if current_hash != stored_hash:
        hash_file.write_text(current_hash, encoding="utf-8")
        return True
    return False


# ---------------------------------------------------------------------------
# JSON path utilities
# ---------------------------------------------------------------------------

def parse_path(path: str) -> list[str | int]:
    """Parses paths like 'experiences[0].responsibilities[2]' into parts."""
    tokens = path.split(".")
    parts: list[str | int] = []
    for token in tokens:
        match = re.match(r"^(\w+)(?:\[(\d+)\])?$", token)
        if match:
            parts.append(match.group(1))
            if match.group(2) is not None:
                parts.append(int(match.group(2)))
        else:
            parts.append(token)
    return parts


def resolve_path(data: dict | list, path: str) -> Any:
    """Resolves a JSON path to its current value. Returns None if not found."""
    parts = parse_path(path)
    curr: Any = data
    for part in parts:
        if isinstance(curr, list):
            if isinstance(part, int) and 0 <= part < len(curr):
                curr = curr[part]
            else:
                return None
        elif isinstance(curr, dict):
            curr = curr.get(part)
            if curr is None:
                return None
        else:
            return None
    return curr


def apply_proposal_to_dict(resume: dict, proposal: dict) -> None:
    """Applies a ResumeProposal to the resume dict programmatically."""
    path = proposal.get("target_section", "")
    action = proposal.get("proposed_action", "add")
    value = proposal.get("exact_change", "")

    parts = parse_path(path)
    if not parts:
        return

    curr: Any = resume
    for part in parts[:-1]:
        if isinstance(curr, list):
            if isinstance(part, int) and 0 <= part < len(curr):
                curr = curr[part]
            else:
                return
        elif isinstance(curr, dict):
            if part not in curr:
                idx = parts.index(part)
                next_part = parts[idx + 1] if idx + 1 < len(parts) else ""
                curr[part] = [] if isinstance(next_part, int) else {}
            curr = curr[part]

    last_key = parts[-1]

    if action == "add":
        if isinstance(curr, dict):
            existing = curr.get(last_key)
            if isinstance(existing, list):
                if isinstance(value, list):
                    for v in value:
                        if v not in existing:
                            existing.append(v)
                elif value not in existing:
                    existing.append(value)
            else:
                curr[last_key] = value
        elif isinstance(curr, list) and isinstance(last_key, int):
            if 0 <= last_key < len(curr):
                if isinstance(curr[last_key], list):
                    if value not in curr[last_key]:
                        curr[last_key].append(value)
                else:
                    curr[last_key] = value
    elif action == "modify":
        if isinstance(curr, dict):
            curr[last_key] = value
        elif isinstance(curr, list) and isinstance(last_key, int):
            if 0 <= last_key < len(curr):
                curr[last_key] = value
    elif action == "delete":
        if isinstance(curr, dict):
            curr.pop(last_key, None)
        elif isinstance(curr, list) and isinstance(last_key, int):
            if 0 <= last_key < len(curr):
                curr.pop(last_key)


# ---------------------------------------------------------------------------
# User input classification
# ---------------------------------------------------------------------------

def is_undo(input_text: str) -> bool:
    """Check if user wants to undo the last approved change."""
    return "undo" in input_text.strip().lower()


def is_rejection(input_text: str) -> bool:
    clean = input_text.strip().lower()
    # "undo" should NOT be treated as rejection
    if is_undo(input_text):
        return False
    return any(p in clean for p in ["no", "decline", "reject", "cancel", "dont", "don't", "skip"])


def is_approval(input_text: str) -> bool:
    clean = input_text.strip().lower()
    if is_undo(input_text) or is_rejection(input_text):
        return False
    return any(p in clean for p in ["approve", "yes", "accept", "confirm", "ok", "sure", "y"]) or clean == ""
