"""Application configuration (single source for defaults)."""

import os
from pathlib import Path

DEFAULT_EMPLOYEES_JSON = Path(__file__).resolve().parent / "employees.json"
EMPLOYEES_JSON_ENV = "EMPLOYEES_JSON"


def get_employees_json_path() -> Path:
    override = os.environ.get(EMPLOYEES_JSON_ENV)
    if override:
        return Path(override).expanduser().resolve()
    return DEFAULT_EMPLOYEES_JSON
