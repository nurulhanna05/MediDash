"""SQLite persistence and CSV import operations for MediDash."""
import csv
import sqlite3

from pathlib import Path
from typing import Any

from models import Patient, validate_patient


DEFAULT_DB_PATH = Path("data") / "medidash.db"


def _fetch_dicts(
    sql: str,
    params: tuple = (),
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Run a SELECT query and return each row as a dictionary."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def setup_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Create the database directory and patient table when they do not exist."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            blood_type TEXT,
            bp_systolic INTEGER,
            bp_diastolic INTEGER,
            sugar REAL,
            cholesterol REAL,
            height REAL,
            weight REAL,
            bmi REAL,
            bmi_category TEXT,
            risk_level TEXT,
            reviewed INTEGER NOT NULL DEFAULT 0
        )
    """)
    # Databases created before the reviewed column existed need it added.
    columns = [row[1] for row in cursor.execute("PRAGMA table_info(patients)")]
    if "reviewed" not in columns:
        cursor.execute(
            "ALTER TABLE patients ADD COLUMN reviewed INTEGER NOT NULL DEFAULT 0"
        )
    conn.commit()
    conn.close()


def add_patient(
    patient: Patient,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> None:
    """Insert one patient into the database.

    Raises sqlite3.IntegrityError when the patient ID already exists.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO patients (patient_id, name, age, gender, blood_type, bp_systolic, bp_diastolic, sugar, cholesterol, height, weight, bmi, bmi_category, risk_level)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (patient.patient_id, patient.name, patient.age, patient.gender, patient.blood_type, patient.bp_systolic, patient.bp_diastolic, patient.sugar, patient.cholesterol, patient.height, patient.weight, patient.bmi, patient.bmi_category, patient.risk_level))
        conn.commit()
    finally:
        conn.close()


def update_patient(
    patient: Patient,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> bool:
    """Replace the stored details of an existing patient.

    The caller recalculates BMI and risk level on the Patient before saving.
    Returns False when no patient has this ID.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE patients
        SET name = ?, age = ?, gender = ?, blood_type = ?, bp_systolic = ?, bp_diastolic = ?, sugar = ?, cholesterol = ?, height = ?, weight = ?, bmi = ?, bmi_category = ?, risk_level = ?
        WHERE patient_id = ?
    """, (patient.name, patient.age, patient.gender, patient.blood_type, patient.bp_systolic, patient.bp_diastolic, patient.sugar, patient.cholesterol, patient.height, patient.weight, patient.bmi, patient.bmi_category, patient.risk_level, patient.patient_id))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated


def set_reviewed(
    patient_id: str,
    reviewed: bool,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> bool:
    """Mark a patient as reviewed by a nurse (unflagged) or not (flagged).

    Returns False when no patient has this ID.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE patients SET reviewed = ? WHERE patient_id = ?",
        (int(reviewed), patient_id),
    )
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated


def delete_patient(
    patient_id: str,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> bool:
    """Delete one patient by ID. Returns False when no patient has this ID."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def get_all_patients(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Return all patients as dictionaries using the agreed field names."""
    return _fetch_dicts("SELECT * FROM patients", db_path=db_path)


def search_patient(
    query: str,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Search patients by ID or name and return matching dictionaries."""
    return _fetch_dicts("""
        SELECT * FROM patients
        WHERE patient_id LIKE ? OR name LIKE ?
    """, (f"%{query}%", f"%{query}%"), db_path)


def filter_high_risk(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Return patients classified as high risk."""
    return _fetch_dicts("""
        SELECT * FROM patients
        WHERE risk_level = ?
    """, ("High",), db_path)


def import_csv(
    csv_path: str | Path,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> int:
    """Import patients from CSV and return the number of records imported.

    BMI, BMI category and risk level are calculated by the Patient class,
    not read from the CSV. Invalid rows and duplicate IDs are skipped.
    Raises FileNotFoundError when csv_path does not exist.
    """
    count = 0
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                patient = Patient(
                    patient_id=row["patient_id"].strip(),
                    name=row["name"].strip(),
                    age=int(row["age"]),
                    gender=row["gender"].strip(),
                    blood_type=row["blood_type"].strip(),
                    bp_systolic=int(row["bp_systolic"]),
                    bp_diastolic=int(row["bp_diastolic"]),
                    sugar=float(row["sugar"]),
                    cholesterol=float(row["cholesterol"]),
                    height=float(row["height"]),
                    weight=float(row["weight"]),
                )
                validate_patient(patient)
                patient.calculate_bmi()
                patient.classify_bmi()
                patient.assess_risk()
                add_patient(patient, db_path)
            except (ValueError, KeyError, sqlite3.IntegrityError):
                continue
            count += 1
    return count
