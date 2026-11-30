import csv

from .planner import COLUMNS


def export_csv(plan: list[dict], path: str) -> str:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(plan)
    return path
