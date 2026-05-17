# Run API docs: uvicorn app:app --reload  →  http://127.0.0.1:8000/docs

from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Any, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from manager_contracts import ContractManager
from manager_employees import EmployeeManager

app = FastAPI(
    title="Employee Directory",
    description="Manage employees and employment contracts (JSON storage).",
    version="1.0.0",
)


# --- Dependency injection (single shared EmployeeManager per process) ---


@lru_cache
def get_employee_manager() -> EmployeeManager:
    return EmployeeManager()


def get_contract_manager(
    em: Annotated[EmployeeManager, Depends(get_employee_manager)],
) -> ContractManager:
    return ContractManager(em)


# --- Schemas ---


class ContractCreate(BaseModel):
    start_date: str = Field(..., examples=["2023-02-15"])
    end_date: str = Field(..., examples=["2024-02-15"])
    salary: float = Field(..., gt=0, examples=[3500.0])


class ContractUpdate(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    salary: Optional[float] = Field(default=None, gt=0)


class ContractOut(BaseModel):
    contract_id: int
    start_date: str
    end_date: str
    salary: float


class EmployeeCreate(BaseModel):
    name: str
    position: str


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None


class EmployeeOut(BaseModel):
    id: int
    name: str
    position: str
    contracts: list[ContractOut]


class ContractReportRow(BaseModel):
    employee_id: int
    employee_name: str
    contract: ContractOut


def _employee_to_out(d: dict[str, Any]) -> EmployeeOut:
    return EmployeeOut(
        id=d["id"],
        name=d["name"],
        position=d["position"],
        contracts=[ContractOut(**c) for c in d.get("contracts", [])],
    )


# --- Employees ---


@app.post("/employees", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def create_employee(
    body: EmployeeCreate,
    em: Annotated[EmployeeManager, Depends(get_employee_manager)],
) -> EmployeeOut:
    raw = em.add_employee(body.name, body.position)
    return _employee_to_out(raw)


@app.get("/employees", response_model=list[EmployeeOut])
def list_employees(
    em: Annotated[EmployeeManager, Depends(get_employee_manager)],
) -> list[EmployeeOut]:
    return [_employee_to_out(e) for e in em.list_employees()]


@app.get("/employees/{employee_id}", response_model=EmployeeOut)
def get_employee(
    employee_id: int,
    em: Annotated[EmployeeManager, Depends(get_employee_manager)],
) -> EmployeeOut:
    found = em.search_employee(employee_id)
    if found is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return _employee_to_out(found)


@app.patch("/employees/{employee_id}", response_model=EmployeeOut)
def patch_employee(
    employee_id: int,
    body: EmployeeUpdate,
    em: Annotated[EmployeeManager, Depends(get_employee_manager)],
) -> EmployeeOut:
    if body.name is None and body.position is None:
        raise HTTPException(status_code=422, detail="No fields to update")
    updated = em.update_employee(
        employee_id,
        name=body.name,
        position=body.position,
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return _employee_to_out(updated)


@app.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(
    employee_id: int,
    em: Annotated[EmployeeManager, Depends(get_employee_manager)],
) -> None:
    if not em.delete_employee(employee_id):
        raise HTTPException(status_code=404, detail="Employee not found")


# --- Contracts ---


@app.post(
    "/employees/{employee_id}/contracts",
    response_model=ContractOut,
    status_code=status.HTTP_201_CREATED,
)
def add_contract(
    employee_id: int,
    body: ContractCreate,
    cm: Annotated[ContractManager, Depends(get_contract_manager)],
) -> ContractOut:
    try:
        raw = cm.associate_contract(
            employee_id,
            body.start_date,
            body.end_date,
            body.salary,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    return ContractOut(**raw)


@app.patch(
    "/employees/{employee_id}/contracts/{contract_id}",
    response_model=ContractOut,
)
def patch_contract(
    employee_id: int,
    contract_id: int,
    body: ContractUpdate,
    cm: Annotated[ContractManager, Depends(get_contract_manager)],
) -> ContractOut:
    if body.start_date is None and body.end_date is None and body.salary is None:
        raise HTTPException(status_code=422, detail="No fields to update")
    updated = cm.update_contract(
        employee_id,
        contract_id,
        start_date=body.start_date,
        end_date=body.end_date,
        salary=body.salary,
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Employee or contract not found")
    return ContractOut(**updated)


# --- Reports ---


@app.get("/reports/expired-contracts", response_model=list[ContractReportRow])
def report_expired(
    cm: Annotated[ContractManager, Depends(get_contract_manager)],
) -> list[ContractReportRow]:
    rows = cm.list_expired_contracts()
    return [
        ContractReportRow(
            employee_id=r["employee_id"],
            employee_name=r["employee_name"],
            contract=ContractOut(**r["contract"]),
        )
        for r in rows
    ]


@app.get("/reports/active-contracts", response_model=list[ContractReportRow])
def report_active(
    cm: Annotated[ContractManager, Depends(get_contract_manager)],
) -> list[ContractReportRow]:
    rows = cm.list_active_contracts()
    return [
        ContractReportRow(
            employee_id=r["employee_id"],
            employee_name=r["employee_name"],
            contract=ContractOut(**r["contract"]),
        )
        for r in rows
    ]
