"""Thin LLM client (stdlib only). Returns None when no API key so the caller can fall back."""
import json
import os
import urllib.request

from .models import StudyRequest
from .planner import COLUMNS

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = os.getenv("STUDY_PLAN_MODEL", "claude-sonnet-5-5")


def build_prompt(request: StudyRequest) -> str:
    subjects = "\n".join(
        f"- {s.name} (difficulty {s.difficulty}/5): {', '.join(s.topics)}" for s in request.subjects
    )
    return (
        f"Create a day-wise study timetable.\n"
        f"Days left (computed by Python): {request.days_left}\n"
        f"Hours available per day: {request.hours_per_day}\n"
        f"Subjects and syllabus:\n{subjects}\n\n"
        f"Rules: spend more time on harder subjects, mix subjects within a day, "
        f"keep the last days for revision, never exceed the daily hours.\n"
        f"Reply with ONLY a JSON array. Each item must have keys: {', '.join(COLUMNS)}. "
        f"Day is 1..{request.days_left}, Date is YYYY-MM-DD starting {request.today.isoformat()} + 1 day, "
        f"Type is 'Study' or 'Revision'."
    )


def ask_llm(request: StudyRequest) -> list[dict] | None:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    body = json.dumps({
        "model": MODEL,
        "max_tokens": 8000,
        "messages": [{"role": "user", "content": build_prompt(request)}],
    }).encode()
    req = urllib.request.Request(API_URL, data=body, headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = json.load(resp)["content"][0]["text"]
    return json.loads(text.strip().removeprefix("```json").removeprefix("```").removesuffix("```"))
