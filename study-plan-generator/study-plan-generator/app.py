"""CLI entry point.  Usage: python app.py --input sample_input.json --out study_plan.csv"""
import argparse
import json
from datetime import date

from study_planner.exporter import export_csv
from study_planner.llm import ask_llm
from study_planner.models import StudyRequest, Subject
from study_planner.planner import build_offline_plan, validate_plan


def load_request(path: str) -> StudyRequest:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    subjects = [Subject(s["name"], s["topics"], s.get("difficulty", 3)) for s in data["subjects"]]
    return StudyRequest(subjects, date.fromisoformat(data["exam_date"]), int(data["hours_per_day"]))


def ask_interactively() -> StudyRequest:
    subjects = []
    while True:
        name = input("Subject name (blank to finish): ").strip()
        if not name:
            break
        topics = [t.strip() for t in input("  Syllabus topics (comma separated): ").split(",") if t.strip()]
        difficulty = int(input("  Difficulty 1-5: ") or 3)
        subjects.append(Subject(name, topics, difficulty))
    exam = date.fromisoformat(input("Exam date (YYYY-MM-DD): "))
    return StudyRequest(subjects, exam, int(input("Study hours per day: ")))


def generate(request: StudyRequest, offline: bool = False) -> tuple[list[dict], str]:
    request.validate()
    if not offline:
        try:
            plan = ask_llm(request)
            if plan:
                return validate_plan(plan, request), "LLM"
        except Exception as exc:  # network error, bad JSON, invalid plan
            print(f"LLM unavailable ({exc}); using offline planner.")
    return build_offline_plan(request), "offline planner"


def main() -> None:
    parser = argparse.ArgumentParser(description="Study Plan Generator")
    parser.add_argument("--input", help="JSON file with subjects, exam_date, hours_per_day")
    parser.add_argument("--out", default="study_plan.csv")
    parser.add_argument("--offline", action="store_true", help="skip the LLM call")
    args = parser.parse_args()

    request = load_request(args.input) if args.input else ask_interactively()
    print(f"Days left until exam: {request.days_left}")
    plan, source = generate(request, args.offline)
    print(f"Plan built by: {source}")
    print(f"Saved {len(plan)} rows to {export_csv(plan, args.out)}")


if __name__ == "__main__":
    main()
