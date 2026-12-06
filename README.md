# HomeOps

HomeOps is a small single-user home maintenance tracker built with Python, NiceGUI, and SQLite.

For complete project documentation, see `PROJECT_DOCUMENTATION.md`.

This first version supports:

- Creating recurring maintenance tasks
- Updating and deactivating tasks
- Marking tasks complete and recording history
- Automatically calculating `next_due` using `completed_date + frequency_days`, clamped to today when needed
- Viewing overdue tasks, due-soon tasks, and recent completions on a dashboard
- Toggling between light and dark mode from the app header

## Tech Stack

- Python
- NiceGUI
- SQLite (`sqlite3` from Python standard library)

## Project Structure

```text
HomeOps/
├── main.py
├── requirements.txt
├── assets/
│   └── images/
├── data/
│   └── homeops.db
├── models/
│   ├── __init__.py
│   ├── maintenance_task.py
│   └── maintenance_history.py
├── services/
│   ├── __init__.py
│   ├── database_manager_service.py
│   ├── maintenance_service.py
│   └── validation_service.py
└── ui/
    ├── __init__.py
    ├── dashboard.py
    ├── tasks_view.py
    ├── task_form.py
    └── history_view.py
```

## Run Locally

### Windows (PowerShell)

```powershell
git clone https://github.com/miller2590/HomeOps.git
cd HomeOps
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

### macOS (Terminal)

```bash
git clone https://github.com/miller2590/HomeOps.git
cd HomeOps
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

When the app starts, SQLite is initialized automatically at `data/homeops.db`.

## Run Tests

```powershell
python -m pytest -q
```

The test suite includes service unit tests and NiceGUI user-simulation UI tests.

## Scope Notes

The first version intentionally excludes authentication, cloud sync, notifications, budgeting, receipts, and multi-property support.

## License

This project is licensed under the MIT License. See `LICENSE` for details.
