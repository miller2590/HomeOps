from datetime import date, timedelta

import pytest

from services.database_manager_service import DatabaseManager
from models import MaintenanceTask
from services.maintenance_service import MaintenanceService
from services.validation_service import ValidationError


@pytest.fixture
def maintenance_service(tmp_path):
    db_manager = DatabaseManager(db_path=tmp_path / "homeops_test.db")
    return MaintenanceService(db_manager)


def test_calculate_next_due_date_clamps_to_today(maintenance_service: MaintenanceService) -> None:
    today = date.today()
    completed_date = today - timedelta(days=10)

    next_due = maintenance_service.calculate_next_due_date(completed_date, 1)

    assert next_due == today


def test_create_task_normalizes_inputs_and_sets_next_due(
    maintenance_service: MaintenanceService,
) -> None:
    today = date.today()
    task = maintenance_service.create_task(
        name="  Replace batteries  ",
        category="  Safety  ",
        frequency_days="30",
        last_completed=today.isoformat(),
        notes="  Hallway smoke alarm  ",
    )

    assert task.task_id is not None
    assert task.name == "Replace batteries"
    assert task.category == "Safety"
    assert task.frequency_days == 30
    assert task.last_completed == today
    assert task.next_due == today + timedelta(days=30)
    assert task.notes == "Hallway smoke alarm"


def test_update_task_raises_for_missing_task(maintenance_service: MaintenanceService) -> None:
    with pytest.raises(ValidationError, match="Task with ID 999 was not found"):
        maintenance_service.update_task(
            task_id=999,
            name="Replace filter",
            category="HVAC",
            frequency_days=90,
            last_completed=None,
            notes=None,
        )


def test_delete_task_soft_deactivates_task(maintenance_service: MaintenanceService) -> None:
    task = maintenance_service.create_task(
        name="Flush water heater",
        category="Plumbing",
        frequency_days=365,
    )

    maintenance_service.delete_task(task.task_id)

    deactivated_task = maintenance_service.get_task(task.task_id)
    assert deactivated_task.active == 0
    assert len(maintenance_service.get_active_tasks()) == 0


def test_mark_task_complete_updates_task_and_records_history(
    maintenance_service: MaintenanceService,
) -> None:
    task = maintenance_service.create_task(
        name="Test GFCI outlets",
        category="Electrical",
        frequency_days=180,
    )
    completion_date = date(2026, 7, 10)

    updated_task = maintenance_service.mark_task_complete(
        task_id=task.task_id,
        completed_date=completion_date,
        notes="Kitchen and garage checked",
    )

    assert updated_task.last_completed == completion_date
    assert updated_task.next_due == completion_date + timedelta(days=180)

    history = maintenance_service.get_history(task_id=task.task_id)
    assert len(history) == 1
    assert history[0]["task_id"] == task.task_id
    assert history[0]["task_name"] == "Test GFCI outlets"
    assert history[0]["completed_date"] == completion_date
    assert history[0]["notes"] == "Kitchen and garage checked"


def test_get_task_status_covers_all_statuses(maintenance_service: MaintenanceService) -> None:
    today = date(2026, 8, 1)

    unscheduled = MaintenanceTask(
        task_id=1,
        name="A",
        category=None,
        frequency_days=30,
        last_completed=None,
        next_due=None,
        notes=None,
    )
    overdue = MaintenanceTask(
        task_id=2,
        name="B",
        category=None,
        frequency_days=30,
        last_completed=None,
        next_due=today - timedelta(days=1),
        notes=None,
    )
    due_soon = MaintenanceTask(
        task_id=3,
        name="C",
        category=None,
        frequency_days=30,
        last_completed=None,
        next_due=today + timedelta(days=30),
        notes=None,
    )
    current = MaintenanceTask(
        task_id=4,
        name="D",
        category=None,
        frequency_days=30,
        last_completed=None,
        next_due=today + timedelta(days=31),
        notes=None,
    )

    assert maintenance_service.get_task_status(unscheduled, today=today) == "Unscheduled"
    assert maintenance_service.get_task_status(overdue, today=today) == "Overdue"
    assert maintenance_service.get_task_status(due_soon, today=today) == "Due Soon"
    assert maintenance_service.get_task_status(current, today=today) == "Current"
