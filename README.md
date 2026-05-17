# Employee Directory

## Project objective

This project is a small **employee directory** with **employment contracts**, exposed through a **FastAPI** HTTP API (with automatic **OpenAPI/Swagger** docs) and a **terminal menu** in `main.py`. Data is stored in a JSON file (`employees.json` by default), including employees and their nested contracts. The API supports creating and updating employees and contracts, listing data, and simple **reports** such as **expired** or **active** contracts. Automated tests use **pytest**.

## Installation and execution

1. **Requirements:** Python 3.9 or newer.
2. **Clone or open** the project and go to the project root (the folder that contains `app.py` and `requirements.txt`).
3. **Virtual environment (recommended):**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Run the HTTP API** (Swagger UI at `/docs`):

   ```bash
   uvicorn app:app --reload
   ```

   Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in a browser.

5. **Run the interactive CLI:**

   ```bash
   python main.py
   ```

6. **Run tests:**

   ```bash
   pytest
   ```

   `pytest.ini` configures `pythonpath` so imports resolve from the project root.

7. **Optional — JSON file location:** set the environment variable `EMPLOYEES_JSON` to an absolute or relative path. If unset, the app uses `employees.json` next to `config.py`.

## Usage example

### REST API (`curl`)

With the server running (`uvicorn app:app --reload`):

1. Create an employee:

   ```bash
   curl -s -X POST http://127.0.0.1:8000/employees \
     -H "Content-Type: application/json" \
     -d '{"name":"Carlos Pérez","position":"Developer"}'
   ```

   Note the returned `id` (example assumes `1` below).

2. Add a contract for that employee:

   ```bash
   curl -s -X POST http://127.0.0.1:8000/employees/1/contracts \
     -H "Content-Type: application/json" \
     -d '{"start_date":"2023-02-15","end_date":"2024-02-15","salary":3500}'
   ```

3. List contracts that are **expired** relative to today:

   ```bash
   curl -s http://127.0.0.1:8000/reports/expired-contracts
   ```

4. Other useful endpoints:

   | Method | Path | Purpose |
   |--------|------|---------|
   | `GET` | `/employees` | List all employees |
   | `GET` | `/employees/{employee_id}` | Get one employee |
   | `PATCH` | `/employees/{employee_id}` | Update name/position |
   | `DELETE` | `/employees/{employee_id}` | Delete employee |
   | `PATCH` | `/employees/{employee_id}/contracts/{contract_id}` | Update a contract |
   | `GET` | `/reports/active-contracts` | Contracts not yet expired |

You can perform the same operations from **Swagger UI** at `/docs` without using `curl`.

### CLI (`main.py`)

Run `python main.py`, then use the menu: add an employee (option **2**), add a contract (option **6**), and list expired contracts (option **7**), analogous to the HTTP flow above.
