"""SQLite persistence and CSV import operations for MediDash."""

from pathlib import Path
from typing import Any

from models import Patient


DEFAULT_DB_PATH = Path("data") / "medidash.db"


def setup_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Create the database directory and patient table when they do not exist."""
    raise NotImplementedError


def add_patient(
    patient: Patient,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> None:
    """Insert one patient into the database."""
    raise NotImplementedError


def get_all_patients(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Return all patients as dictionaries using the agreed field names."""
    raise NotImplementedError


def search_patient(
    query: str,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Search patients by ID or name and return matching dictionaries."""
    raise NotImplementedError


def filter_high_risk(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Return patients classified as high risk."""
    raise NotImplementedError


def import_csv(
    csv_path: str | Path,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> int:
    """Import patients from CSV and return the number of records imported."""
    raise NotImplementedError
