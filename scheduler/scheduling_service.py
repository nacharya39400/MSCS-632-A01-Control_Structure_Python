from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Set
import random

from .models import Employee, Shift, Day, next_day


MIN_EMPLOYEES_PER_SHIFT = 2
# To demonstrate "preferred shift full" conflicts, we treat capacity as 2.
SHIFT_CAPACITY = 2
MAX_DAYS_PER_EMPLOYEE = 5


@dataclass(frozen=True)
class ScheduleResult:
    assignments: Dict[Day, Dict[Shift, List[Employee]]]
    notes: List[str]


def generate_weekly_schedule(employees: List[Employee], rng: Optional[random.Random] = None) -> ScheduleResult:
    """Generate a weekly schedule.
    Rules:
      - No employee works more than one shift per day
      - Each employee works at most 5 days/week
      - Each day has 3 shifts; each shift tries to have at least 2 employees
      - If a preferred shift is full (capacity=2), try other shifts same day, else next day
      - If a shift has fewer than 2 employees after preference assignment, randomly fill

    Note: If there are not enough employees to satisfy the minimums, we fill as many slots as possible.
    """

    rng = rng or random.Random()
    notes: List[str] = []

    # Initialize assignments: day -> shift -> list of employees
    schedule: Dict[Day, Dict[Shift, List[Employee]]] = {
        day: {shift: [] for shift in Shift} for day in Day.ordered_week()
    }

    # Track employee workdays so we can enforce max 5 days and max 1 shift/day
    employee_work_days: Dict[str, Set[Day]] = {e.id: set() for e in employees}

    # A) First pass: assign preferences, resolving conflicts when preferred shift is full
    for e in employees:
        for day in Day.ordered_week():
            if len(employee_work_days[e.id]) >= MAX_DAYS_PER_EMPLOYEE:
                continue
            if day in employee_work_days[e.id]:
                continue

            preferred = e.preference_for(day)
            if preferred is None:
                continue

            preferred_list = schedule[day][preferred]
            if len(preferred_list) < SHIFT_CAPACITY:
                preferred_list.append(e)
                employee_work_days[e.id].add(day)
            else:
                resolved = _resolve_conflict(e, day, schedule, employee_work_days, rng)
                if not resolved:
                    notes.append(
                        f"Could not place {e.name} for {day.label} (preferences full)."
                    )

    # B) Second pass: ensure at least 2 employees per shift per day by random assignment
    for day in Day.ordered_week():
        for shift in Shift:
            assigned = schedule[day][shift]

            while len(assigned) < MIN_EMPLOYEES_PER_SHIFT:
                chosen = _pick_random_eligible(employees, day, employee_work_days, rng)
                if chosen is None:
                    notes.append(
                        f"Not enough employees to fully staff {day.label} {shift.label}."
                    )
                    break

                assigned.append(chosen)
                employee_work_days[chosen.id].add(day)

    # C) Notes: summarize how many days each person got (preserve input order)
    for e in employees:
        notes.append(f"{e.name} scheduled for {len(employee_work_days[e.id])} day(s).")

    return ScheduleResult(assignments=schedule, notes=notes)


def _resolve_conflict(
    e: Employee,
    day: Day,
    schedule: Dict[Day, Dict[Shift, List[Employee]]],
    employee_work_days: Dict[str, Set[Day]],
    rng: random.Random,
) -> bool:
    """Conflict rule:

    - If preferred shift is full (capacity reached), try other shifts on the same day.
    - If none available, try the next day.
    """

    # Try same day, different shift
    alternatives = list(Shift)
    rng.shuffle(alternatives)

    for alt in alternatives:
        if day in employee_work_days[e.id]:
            return False  # already working today

        slot = schedule[day][alt]
        if len(slot) < SHIFT_CAPACITY:
            slot.append(e)
            employee_work_days[e.id].add(day)
            return True

    # Try next day
    nxt = next_day(day)
    if len(employee_work_days[e.id]) >= MAX_DAYS_PER_EMPLOYEE:
        return False

    if nxt not in employee_work_days[e.id]:
        next_day_alts = list(Shift)
        rng.shuffle(next_day_alts)
        for alt in next_day_alts:
            slot = schedule[nxt][alt]
            if len(slot) < SHIFT_CAPACITY:
                slot.append(e)
                employee_work_days[e.id].add(nxt)
                return True

    return False


def _pick_random_eligible(
    employees: List[Employee],
    day: Day,
    employee_work_days: Dict[str, Set[Day]],
    rng: random.Random,
) -> Optional[Employee]:
    eligible: List[Employee] = []

    for e in employees:
        worked = employee_work_days.get(e.id)
        if worked is None:
            continue

        not_working_today = day not in worked
        under_max_days = len(worked) < MAX_DAYS_PER_EMPLOYEE

        if not_working_today and under_max_days:
            eligible.append(e)

    if not eligible:
        return None

    return rng.choice(eligible)
