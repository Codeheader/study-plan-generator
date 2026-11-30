from dataclasses import dataclass, field
from datetime import date


@dataclass
class Subject:
    name: str
    topics: list[str]
    difficulty: int = 3  # 1 (easy) to 5 (hard)

    def __post_init__(self):
        if not self.topics:
            raise ValueError(f"Subject '{self.name}' needs at least one topic")
        if not 1 <= self.difficulty <= 5:
            raise ValueError("difficulty must be between 1 and 5")


@dataclass
class StudyRequest:
    subjects: list[Subject]
    exam_date: date
    hours_per_day: int
    today: date = field(default_factory=date.today)

    @property
    def days_left(self) -> int:
        return (self.exam_date - self.today).days

    def validate(self) -> None:
        if not self.subjects:
            raise ValueError("Add at least one subject")
        if self.hours_per_day < 1:
            raise ValueError("hours_per_day must be at least 1")
        if self.days_left < 1:
            raise ValueError("Exam date must be in the future")
