"""Employee CRUD and persistence in employees.json."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, Optional

from config import get_employees_json_path


class EmployeeManager:
    """Loads/saves the employee directory JSON and performs employee operations."""

    def __init__(self, json_path: Optional[Path] = None) -> None:
        self._path = json_path if json_path is not None else get_employees_json_path()

    @property
    def path(self) -> Path:
        return self._path

    def _ensure_file(self) -> None:
        if not self._path.exists():
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._save({"employees": []})

    def _load(self) -> dict[str, Any]:
        self._ensure_file()
        with self._path.open(encoding="utf-8") as f:
            return json.load(f)

    def _save(self, data: dict[str, Any]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _next_employee_id(self, employees: list[dict[str, Any]]) -> int:
        if not employees:
            return 1
        return max(e["id"] for e in employees) + 1

    def add_employee(self, name: str, position: str) -> dict[str, Any]:
        data = self._load()
        employees: list = data["employees"]
        emp = {
            "id": self._next_employee_id(employees),
            "name": name,
            "position": position,
            "contracts": [],
        }
        employees.append(emp)
        self._save(data)
        return copy.deepcopy(emp)

    def delete_employee(self, employee_id: int) -> bool:
        data = self._load()
        employees: list = data["employees"]
        before = len(employees)
        data["employees"] = [e for e in employees if e["id"] != employee_id]
        removed = len(data["employees"]) < before
        if removed:
            self._save(data)
        return removed

    def search_employee(self, employee_id: int) -> Optional[dict[str, Any]]:
        data = self._load()
        for e in data["employees"]:
            if e["id"] == employee_id:
                return copy.deepcopy(e)
        return None

    def list_employees(self) -> list[dict[str, Any]]:
        data = self._load()
        return copy.deepcopy(data["employees"])

    def update_employee(
        self,
        employee_id: int,
        *,
        name: Optional[str] = None,
        position: Optional[str] = None,
        contracts: Optional[list[dict[str, Any]]] = None,
    ) -> Optional[dict[str, Any]]:
        data = self._load()
        for e in data["employees"]:
            if e["id"] == employee_id:
                if name is not None:
                    e["name"] = name
                if position is not None:
                    e["position"] = position
                if contracts is not None:
                    e["contracts"] = contracts
                self._save(data)
                return copy.deepcopy(e)
        return None
