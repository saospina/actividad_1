"""Unit tests for employee and contract managers (isolated JSON files)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from manager_contracts import ContractManager
from manager_employees import EmployeeManager


@pytest.fixture
def store_path(tmp_path: Path) -> Path:
    return tmp_path / "employees.json"


@pytest.fixture
def em(store_path: Path) -> EmployeeManager:
    return EmployeeManager(json_path=store_path)


@pytest.fixture
def cm(em: EmployeeManager) -> ContractManager:
    return ContractManager(em)


def test_add_employee(em: EmployeeManager) -> None:
    emp = em.add_employee("Carlos Pérez", "Developer")
    assert emp["id"] == 1
    assert emp["name"] == "Carlos Pérez"
    assert emp["position"] == "Developer"
    assert emp["contracts"] == []


def test_delete_employee(em: EmployeeManager) -> None:
    em.add_employee("A", "Dev")
    assert em.delete_employee(1) is True
    assert em.search_employee(1) is None


def test_search_employee(em: EmployeeManager) -> None:
    em.add_employee("A", "Dev")
    found = em.search_employee(1)
    assert found is not None
    assert found["name"] == "A"


def test_employee_has_contract_after_associate(em: EmployeeManager, cm: ContractManager) -> None:
    em.add_employee("A", "Dev")
    c = cm.associate_contract(1, "2023-02-15", "2024-02-15", 3500.0)
    assert "contract_id" in c
    emp = em.search_employee(1)
    assert emp is not None
    assert len(emp["contracts"]) == 1
    assert emp["contracts"][0]["salary"] == 3500.0


def test_list_expired_contracts(cm: ContractManager, em: EmployeeManager) -> None:
    em.add_employee("A", "Dev")
    cm.associate_contract(1, "2020-01-01", "2021-01-01", 1000.0)
    cm.associate_contract(1, "2025-01-01", "2030-01-01", 2000.0)
    ref = date(2026, 5, 17)
    expired = cm.list_expired_contracts(today=ref)
    active = cm.list_active_contracts(today=ref)
    assert len(expired) == 1
    assert expired[0]["contract"]["end_date"] == "2021-01-01"
    assert len(active) == 1
    assert active[0]["contract"]["end_date"] == "2030-01-01"
