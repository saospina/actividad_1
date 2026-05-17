"""Interactive terminal menu for the employee directory."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Optional

from config import get_employees_json_path
from manager_contracts import ContractManager
from manager_employees import EmployeeManager


def _print_json(data: object) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def run_menu(json_path: Optional[Path] = None) -> None:
    path = json_path or get_employees_json_path()
    em = EmployeeManager(json_path=path)
    cm = ContractManager(em)

    while True:
        print("\n=== Employee Directory ===")
        print("1. List employees")
        print("2. Add employee")
        print("3. Search employee by id")
        print("4. Update employee")
        print("5. Delete employee")
        print("6. Add contract to employee")
        print("7. List expired contracts")
        print("8. List active contracts")
        print("9. Show data file path")
        print("0. Quit")
        choice = input("Select option: ").strip()

        if choice == "0":
            print("Goodbye.")
            return
        if choice == "1":
            _print_json(em.list_employees())
        elif choice == "2":
            name = input("Name: ").strip()
            position = input("Position: ").strip()
            _print_json(em.add_employee(name, position))
        elif choice == "3":
            eid = int(input("Employee id: ").strip())
            found = em.search_employee(eid)
            if found is None:
                print("Not found.")
            else:
                _print_json(found)
        elif choice == "4":
            eid = int(input("Employee id: ").strip())
            name = input("New name (empty to skip): ").strip() or None
            pos = input("New position (empty to skip): ").strip() or None
            updated = em.update_employee(eid, name=name, position=pos)
            if updated is None:
                print("Not found.")
            else:
                _print_json(updated)
        elif choice == "5":
            eid = int(input("Employee id: ").strip())
            ok = em.delete_employee(eid)
            print("Deleted." if ok else "Not found.")
        elif choice == "6":
            eid = int(input("Employee id: ").strip())
            start = input("Start date YYYY-MM-DD: ").strip()
            end = input("End date YYYY-MM-DD: ").strip()
            salary = float(input("Salary: ").strip())
            try:
                _print_json(cm.associate_contract(eid, start, end, salary))
            except ValueError as e:
                print(str(e))
        elif choice == "7":
            _print_json(cm.list_expired_contracts())
        elif choice == "8":
            _print_json(cm.list_active_contracts())
        elif choice == "9":
            print(path)
        else:
            print("Invalid option.")


def main() -> None:
    try:
        run_menu()
    except (KeyboardInterrupt, EOFError):
        print("\nInterrupted.", file=sys.stderr)
        sys.exit(130)


if __name__ == "__main__":
    main()
