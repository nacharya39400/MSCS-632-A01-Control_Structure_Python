from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional, List
import uuid


class Shift(Enum):
    MORNING = "Morning"
    AFTERNOON = "Afternoon"
    EVENING = "Evening"

    @property
    def label(self) -> str:
        return str(self.value)


class Day(Enum):
    MONDAY = 1
    TUESDAY = 2
    WEDNESDAY = 3
    THURSDAY = 4
    FRIDAY = 5
    SATURDAY = 6
    SUNDAY = 7

    @property
    def label(self) -> str:
        # "MONDAY" -> "Monday"
        return self.name.capitalize()

    @property
    def form_name(self) -> str:
        return self.name.lower()

    @staticmethod
    def ordered_week() -> List["Day"]:
        return [
            Day.MONDAY,
            Day.TUESDAY,
            Day.WEDNESDAY,
            Day.THURSDAY,
            Day.FRIDAY,
            Day.SATURDAY,
            Day.SUNDAY,
        ]


def next_day(current: Day) -> Day:
    # 1..7 (Mon..Sun)
    next_val = (current.value % 7) + 1
    return Day(next_val)


@dataclass(frozen=True)
class Employee:
    name: str
    preferences: Dict[Day, Optional[Shift]]
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def preference_for(self, day: Day) -> Optional[Shift]:
        return self.preferences.get(day)
