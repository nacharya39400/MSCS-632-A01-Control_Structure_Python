from __future__ import annotations

from typing import List
from threading import Lock

from .models import Employee


class EmployeeStore:
    """Simple in-memory store.
    """

    def __init__(self) -> None:
        self._employees: List[Employee] = []
        self._lock = Lock()

    def add(self, employee: Employee) -> None:
        with self._lock:
            self._employees.append(employee)

    def all(self) -> List[Employee]:
        with self._lock:
            return list(self._employees)

    def clear(self) -> None:
        with self._lock:
            self._employees.clear()

    def size(self) -> int:
        with self._lock:
            return len(self._employees)
