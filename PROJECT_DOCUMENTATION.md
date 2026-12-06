# HomeOps Project Documentation

## 1) Project Overview

HomeOps is a single-user home maintenance tracker built with **Python**, **NiceGUI**, and **SQLite**.  
It helps users track recurring maintenance tasks, mark completed work, and monitor what is overdue or due soon.

The app is desktop/browser-hosted (local web UI) and stores data in a local SQLite database file.

---

## 2) Core Features

- Create maintenance tasks with:
  - name (required)
  - category (optional)
  - frequency in days (required, integer > 0)
  - last completed date (optional)
  - notes (optional)
- Edit existing tasks
- Mark tasks complete and save completion history
- Soft-delete tasks by deactivating them
- Dashboard metrics for:
  - total active tasks
  - overdue tasks
  - due-soon tasks (next 30 days)
  - recently completed items
- Light/Dark mode toggle in the header

---

## 3) Technology Stack

- **Language:** Python (3.10+ required by current type syntax)
- **UI Framework:** NiceGUI
- **Database:** SQLite (via Python `sqlite3`)
- **Testing:** pytest + NiceGUI user simulation

Dependencies are defined in:

- `requirements.txt`

> Note: There is **no** `req.txt` file in this project.

---

## 4) Repository Structure

```text
HomeOps/
├── main.py
├── requirements.txt
├── data/
│   └── homeops.db                      # created automatically on first run
├── assets/
│   └── images/
├── models/
│   ├── __init__.py
│   ├── maintenance_task.py
│   └── maintenance_history.py
├── services/
│   ├── __init__.py
│   ├── database_manager_service.py
│   ├── maintenance_service.py
│   └── validation_service.py
├── ui/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── tasks_view.py
│   ├── task_form.py
│   └── history_view.py
├── tests/
│   ├── test_maintenance_service.py
│   ├── test_validation_service.py
│   └── test_ui_tab_transitions.py
├── README.md
└── PROJECT_DOCUMENTATION.md
```

---

## 5) Local Setup and Run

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

When the app starts:

- static files are served from `assets/`
- SQLite is initialized automatically
- the DB file is created (if missing) at `data/homeops.db`

Open the local URL shown in terminal output (typically `http://localhost:8080`).

---

## 6) How the Application Is Organized

### Entry point (`main.py`)

- Creates a `DatabaseManager`
- Injects it into `MaintenanceService`
- Builds UI pages and starts NiceGUI with title `HomeOps`

### Model layer (`models/`)

- `MaintenanceTask`: task row representation
- `MaintenanceHistory`: completion history row representation

Both use dataclasses with explicit typed fields.

### Data access layer (`services/database_manager_service.py`)

`DatabaseManager` handles all SQL concerns:

- creates tables (if missing)
- inserts/loads/updates/deactivates tasks
- records completion history
- fetches history with optional `task_id` and `limit`
- wraps operations in managed transactions

Important behavior:

- foreign keys are enabled (`PRAGMA foreign_keys = ON`)
- task “deletion” is a soft delete (`active = 0`)
- `record_task_completion` writes history + task update in one transaction

### Business logic layer (`services/maintenance_service.py`)

`MaintenanceService` enforces app rules:

- validation via `ValidationService`
- computes `next_due` as:
  - `completed_date + frequency_days`
  - then clamped to at least today (`max(next_due, today)`)
- maps task status labels:
  - `Unscheduled`
  - `Overdue`
  - `Due Soon` (within 30 days)
  - `Current`

### Validation layer (`services/validation_service.py`)

Validation constraints:

- task name required, max 100 chars
- category optional, max 50 chars
- notes optional, max 1000 chars
- frequency required integer > 0
- dates must be valid ISO format (`YYYY-MM-DD`) if provided
- task IDs must be positive integers

### UI layer (`ui/`)

The home page has three tabs:

1. Dashboard
2. Maintenance Tasks
3. History

Key interactions:

- **Dashboard:** summary counts and tables for overdue, due-soon, and recent completions
- **Maintenance Tasks:** add/edit/mark complete/deactivate task actions
- **History:** tabular completion history

When tasks change, dashboard/history views are refreshed.

---

## 7) Database Schema

### Table: `maintenance_tasks`

- `task_id` INTEGER PRIMARY KEY AUTOINCREMENT
- `name` TEXT NOT NULL
- `category` TEXT
- `frequency_days` INTEGER NOT NULL
- `last_completed` DATE
- `next_due` DATE
- `notes` TEXT
- `active` INTEGER NOT NULL DEFAULT 1

### Table: `maintenance_history`

- `history_id` INTEGER PRIMARY KEY AUTOINCREMENT
- `task_id` INTEGER NOT NULL (FK to `maintenance_tasks.task_id`)
- `completed_date` DATE NOT NULL
- `notes` TEXT

---

## 8) Testing

Run all tests:

```powershell
python -m pytest -q
```

Test coverage includes:

- validation rules
- maintenance service behavior (creation, updates, completion flow, status logic)
- UI tab order and transition configuration

---

## 9) Common Developer Tasks

### Add a task

- Use the **Maintenance Tasks** tab
- Click **Add Task**
- Save valid values (task name + frequency are required)

### Mark a task complete

- Select a task
- Click **Mark Complete**
- Set completion date and optional notes
- Save to update both:
  - task `last_completed` / `next_due`
  - history records

### Deactivate a task

- Select a task
- Click **Delete** (deactivates, does not remove DB row)

---

## 10) Troubleshooting

### PowerShell blocks script activation

If `Activate.ps1` is blocked, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate `.venv` again.

### Dependencies fail to install

- Confirm virtual environment is active
- Re-run:
  - `pip install -r requirements.txt`

### App starts but no data appears

- This can be normal on first run with a new DB
- Add a task in the UI and refresh tabs

### Reset local data (development only)

Delete `data/homeops.db` and rerun `python main.py` to recreate a fresh database.

---

## 11) Current Scope Boundaries

Out of scope in the current version:

- authentication/authorization
- multi-user support
- cloud sync
- notifications/reminders
- receipts/budgeting features

