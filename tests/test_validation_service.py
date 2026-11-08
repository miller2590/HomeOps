from datetime import date

import pytest

from services.validation_service import ValidationError, ValidationService


def test_validate_task_name_trims_whitespace() -> None:
    assert ValidationService.validate_task_name("  Change HVAC filter  ") == "Change HVAC filter"


def test_validate_task_name_rejects_blank_value() -> None:
    with pytest.raises(ValidationError, match="Task name is required"):
        ValidationService.validate_task_name("   ")


def test_validate_frequency_days_accepts_numeric_string() -> None:
    assert ValidationService.validate_frequency_days("14") == 14


def test_validate_frequency_days_rejects_fractional_float() -> None:
    with pytest.raises(ValidationError, match="whole number greater than 0"):
        ValidationService.validate_frequency_days(2.5)


def test_validate_optional_date_parses_iso_date() -> None:
    assert ValidationService.validate_optional_date("2026-01-15", "Last completed") == date(
        2026, 1, 15
    )


def test_validate_optional_date_rejects_bad_format() -> None:
    with pytest.raises(ValidationError, match="YYYY-MM-DD"):
        ValidationService.validate_optional_date("01/15/2026", "Last completed")


def test_validate_optional_text_returns_none_for_blank() -> None:
    assert ValidationService.validate_optional_text("   ", "Notes", 100) is None


def test_validate_task_id_rejects_non_positive_values() -> None:
    with pytest.raises(ValidationError, match="greater than 0"):
        ValidationService.validate_task_id(0)


def test_ensure_task_exists_raises_when_not_found() -> None:
    with pytest.raises(ValidationError, match="Task with ID 10 was not found"):
        ValidationService.ensure_task_exists(10, False)
