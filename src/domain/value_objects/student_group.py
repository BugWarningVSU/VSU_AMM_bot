from dataclasses import dataclass


@dataclass(frozen=True)
class StudentGroup:
    course: int
    direction: str
    number: str
