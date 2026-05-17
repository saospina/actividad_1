"""Employment contracts: associate with employees and query by status."""

from __future__ import annotations

import copy
from datetime import date
from typing import Any, Optional

from protocols import EmployeeStore


class ContractManager:
    """Uses EmployeeStore protocol (DIP): works with any compatible implementation."""

    def __init__(self, employee_store: EmployeeStore) -> None:
        self._employees = employee_store

    def _next_contract_id(self) -> int:
        max_id = 0
        for emp in self._employees.list_employees():
            for c in emp.get("contracts", []):
                cid = c.get("contract_id", 0)
                if cid > max_id:
                    max_id = cid
        return max_id + 1 if max_id > 0 else 101

    def associate_contract(
        self,
        employee_id: int,
        start_date: str,
        end_date: str,
        salary: float,
    ) -> dict[str, Any]:
        emp = self._employees.search_employee(employee_id)
        if emp is None:
            raise ValueError(f"Employee {employee_id} not found")
        contract: dict[str, Any] = {
            "contract_id": self._next_contract_id(),
            "start_date": start_date,
            "end_date": end_date,
            "salary": salary,
        }
        contracts = list(emp["contracts"]) + [contract]
        self._employees.update_employee(employee_id, contracts=contracts)
        return copy.deepcopy(contract)

    def update_contract(
        self,
        employee_id: int,
        contract_id: int,
        *,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        salary: Optional[float] = None,
    ) -> Optional[dict[str, Any]]:
        emp = self._employees.search_employee(employee_id)
        if emp is None:
            return None
        updated: Optional[dict[str, Any]] = None
        new_contracts = []
        for c in emp["contracts"]:
            if c["contract_id"] != contract_id:
                new_contracts.append(c)
                continue
            nc = dict(c)
            if start_date is not None:
                nc["start_date"] = start_date
            if end_date is not None:
                nc["end_date"] = end_date
            if salary is not None:
                nc["salary"] = salary
            updated = nc
            new_contracts.append(nc)
        if updated is None:
            return None
        self._employees.update_employee(employee_id, contracts=new_contracts)
        return copy.deepcopy(updated)

    @staticmethod
    def _is_expired(end_date_str: str, today: date) -> bool:
        y, m, d = map(int, end_date_str.split("-"))
        return date(y, m, d) < today

    def list_expired_contracts(self, *, today: Optional[date] = None) -> list[dict[str, Any]]:
        day = today or date.today()
        rows: list[dict[str, Any]] = []
        for emp in self._employees.list_employees():
            for c in emp.get("contracts", []):
                if self._is_expired(c["end_date"], day):
                    rows.append(
                        {
                            "employee_id": emp["id"],
                            "employee_name": emp["name"],
                            "contract": copy.deepcopy(c),
                        }
                    )
        return rows

    def list_active_contracts(self, *, today: Optional[date] = None) -> list[dict[str, Any]]:
        day = today or date.today()
        rows: list[dict[str, Any]] = []
        for emp in self._employees.list_employees():
            for c in emp.get("contracts", []):
                if not self._is_expired(c["end_date"], day):
                    rows.append(
                        {
                            "employee_id": emp["id"],
                            "employee_name": emp["name"],
                            "contract": copy.deepcopy(c),
                        }
                    )
        return rows
