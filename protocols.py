"""Contracts depend on an employee store protocol (dependency inversion)."""

from __future__ import annotations

from typing import Any, Optional, Protocol, runtime_checkable


@runtime_checkable
class EmployeeStore(Protocol):
    """Minimal surface required to manage contracts."""

    def search_employee(self, employee_id: int) -> Optional[dict[str, Any]]:
        ...

    def list_employees(self) -> list[dict[str, Any]]:
        ...

    def update_employee(
        self,
        employee_id: int,
        *,
        name: Optional[str] = None,
        position: Optional[str] = None,
        contracts: Optional[list[dict[str, Any]]] = None,
    ) -> Optional[dict[str, Any]]:
        ...
