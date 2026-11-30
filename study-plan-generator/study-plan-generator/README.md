# Study Plan Generator

Generates a day-wise study timetable from subjects, syllabus and exam date, then exports it to CSV.

**Pipeline:** inputs (subjects, exam date, hours per day) -> Python counts days left -> LLM builds the day-wise table -> validated -> CSV export.
If no API key is set (or the LLM reply is invalid), a deterministic offline planner builds the table instead.

## Run

    python app.py --input sample_input.json --out study_plan.csv            # LLM if key set, else offline
    python app.py --input sample_input.json --offline                       # force offline planner
    python app.py                                                           # interactive prompts

To use the LLM: `export ANTHROPIC_API_KEY=your_key` (optional `STUDY_PLAN_MODEL`). No third-party packages are needed.

## Test

    python -m unittest discover -s tests -t .

## Structure

    app.py                   CLI
    study_planner/models.py  Subject, StudyRequest (+ days_left)
    study_planner/planner.py Offline planner + LLM output validator
    study_planner/llm.py     Prompt builder + API call
    study_planner/exporter.py CSV export
    tests/                   Unit tests
