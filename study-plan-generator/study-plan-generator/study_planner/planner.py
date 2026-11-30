"""Deterministic planner: used as the offline fallback and as the validator of LLM output."""
from collections import deque
from datetime import timedelta

from .models import StudyRequest

COLUMNS = ["Day", "Date", "Subject", "Topics", "Hours", "Type"]


def split_hours(request: StudyRequest, total_hours: int) -> dict[str, int]:
    """Share hours across subjects by difficulty x syllabus size (largest remainder method)."""
    weights = {s.name: s.difficulty * len(s.topics) for s in request.subjects}
    total_w = sum(weights.values())
    raw = {n: total_hours * w / total_w for n, w in weights.items()}
    alloc = {n: int(v) for n, v in raw.items()}
    leftover = total_hours - sum(alloc.values())
    for n in sorted(raw, key=lambda k: raw[k] - alloc[k], reverse=True)[:leftover]:
        alloc[n] += 1
    return alloc


def revision_days(days_left: int) -> int:
    return 0 if days_left < 5 else min(3, days_left // 5)


def _interleave(queues: dict[str, deque]) -> list[tuple[str, str]]:
    order, slots = list(queues), []
    while any(queues.values()):
        for name in order:
            if queues[name]:
                slots.append((name, queues[name].popleft()))
    return slots


def _rows_for_day(day_no, day_date, slots, kind):
    rows = []
    for subject, topic in slots:
        if rows and rows[-1][2] == subject and rows[-1][3] == topic:
            rows[-1][4] += 1
        else:
            rows.append([day_no, day_date.isoformat(), subject, topic, 1, kind])
    return [dict(zip(COLUMNS, r)) for r in rows]


def build_offline_plan(request: StudyRequest) -> list[dict]:
    request.validate()
    rev = revision_days(request.days_left)
    study_days = request.days_left - rev
    hpd = request.hours_per_day
    alloc = split_hours(request, study_days * hpd)

    queues = {}
    for s in request.subjects:
        n = alloc[s.name]
        queues[s.name] = deque(s.topics[i * len(s.topics) // n] for i in range(n)) if n else deque()
    slots = _interleave(queues)

    plan = []
    for d in range(request.days_left):
        day_date = request.today + timedelta(days=d + 1)
        if d < study_days:
            day_slots, kind = slots[d * hpd:(d + 1) * hpd], "Study"
        else:
            names = [s.name for s in request.subjects]
            day_slots = [(names[i % len(names)], "Revision and practice questions") for i in range(hpd)]
            kind = "Revision"
        plan += _rows_for_day(d + 1, day_date, sorted(day_slots, key=lambda x: x[0]), kind)
    return plan


def validate_plan(plan: list[dict], request: StudyRequest) -> list[dict]:
    """Reject LLM output that is malformed or exceeds the daily hour budget."""
    if not plan:
        raise ValueError("Empty plan")
    per_day: dict[int, float] = {}
    for row in plan:
        missing = [c for c in COLUMNS if c not in row]
        if missing:
            raise ValueError(f"Row missing columns: {missing}")
        per_day[int(row["Day"])] = per_day.get(int(row["Day"]), 0) + float(row["Hours"])
    if max(per_day) > request.days_left or max(per_day.values()) > request.hours_per_day + 0.01:
        raise ValueError("Plan exceeds days left or daily hours")
    return plan
