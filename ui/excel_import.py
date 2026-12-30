"""Import patients from an Excel (.xlsx) or CSV file on the New Patient page."""

import csv
import re
import sqlite3

import flet as ft
from openpyxl import load_workbook

from ui import theme as t
from ui.components import card, notify
from ui.preview import add_patient, next_id
from ui.validation import check

# Accepted column headings (case, spaces and units are ignored).
ALIASES = {
    "name": ["name", "patientname", "fullname"],
    "age": ["age"],
    "gender": ["gender", "sex"],
    "blood_type": ["bloodtype", "bloodgroup", "blood"],
    "height": ["height", "heightm"],
    "weight": ["weight", "weightkg"],
    "bp_systolic": ["systolic", "systolicbp", "bpsystolic", "sbp"],
    "bp_diastolic": ["diastolic", "diastolicbp", "bpdiastolic", "dbp"],
    "cholesterol": ["cholesterol", "cholesterolmmoll"],
    "sugar": ["sugar", "bloodsugar", "bloodsugarmmoll", "glucose",
              "bloodglucose"],
}
NEEDED = list(ALIASES)
BLOOD_TYPES = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]


def _rows(path):
    """Yield every row of the file as a list of cell values."""
    if path.lower().endswith(".csv"):
        with open(path, newline="", encoding="utf-8-sig") as file:
            yield from csv.reader(file)
        return
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        yield from book.active.iter_rows(values_only=True)
    finally:
        book.close()


def _text(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return "" if value is None else str(value).strip()


def import_file(path):
    """Add every valid row. Returns (number added, list of problems)."""
    rows = _rows(path)
    header = next(rows, None)
    if not header:
        raise ValueError("The file is empty.")
    lookup = {name: key for key, names in ALIASES.items() for name in names}
    columns = {}
    for index, heading in enumerate(header):
        key = lookup.get(re.sub("[^a-z]", "", _text(heading).lower()))
        if key and key not in columns:
            columns[key] = index
    missing = [key for key in NEEDED if key not in columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))

    added, problems = 0, []
    for number, row in enumerate(rows, start=2):
        cells = {key: _text(row[i]) if i < len(row) else ""
                 for key, i in columns.items()}
        if not any(cells.values()):
            continue  # blank row
        data, wrong = {}, []
        for key in NEEDED:
            if key == "gender":
                value = cells[key].capitalize()
                problem = "" if value in ("Female", "Male") else \
                    "Use Female or Male."
            elif key == "blood_type":
                value = cells[key].upper()
                problem = "" if value in BLOOD_TYPES else \
                    "Use A+, A-, B+, B-, AB+, AB-, O+ or O-."
            else:
                value, problem = check(key, cells[key])
            if problem:
                wrong.append(f"{key}: {problem}")
            data[key] = value
        top, bottom = data["bp_systolic"], data["bp_diastolic"]
        if not wrong and top <= bottom:
            wrong.append("bp_diastolic: Must be lower than systolic BP.")
        if wrong:
            problems.append(f"Row {number}: " + " ".join(wrong))
            continue
        try:
            add_patient({"patient_id": next_id(), **data})
        except (ValueError, sqlite3.IntegrityError) as error:
            problems.append(f"Row {number}: {error}")
            continue
        added += 1
    return added, problems


def import_card(page, changed, refresh_id):
    """The 'Import from Excel' section. changed() refreshes the dashboard."""
    result = ft.Column(spacing=4)

    def show(lines, color):
        result.controls = [ft.Text(line, color=color, size=13)
                           for line in lines]

    async def choose(e):
        files = await ft.FilePicker().pick_files(
            allow_multiple=False, allowed_extensions=["xlsx", "csv"])
        if not files:
            return
        try:
            added, problems = import_file(files[0].path)
        except Exception as error:  # unreadable file or wrong columns
            show([f"Import failed. {error}"], t.DANGER)
            notify(page, f"Import failed. {error}", "error")
        else:
            lines = [f"Imported {added} patient(s). New IDs were assigned "
                     "automatically."]
            if problems:
                lines.append(f"Skipped {len(problems)} row(s):")
                lines += problems[:8]
                if len(problems) > 8:
                    lines.append(f"...and {len(problems) - 8} more.")
            show(lines, t.DANGER if problems and not added else t.ACCENT)
            if not added:
                notify(page, "No patients imported. See the rows listed "
                       "under the import button.", "error")
            elif problems:
                notify(page, f"Imported {added} patient(s), skipped "
                       f"{len(problems)} row(s).", "warning")
            else:
                notify(page, f"Imported {added} patient(s).")
            changed()
            refresh_id()
        page.update()

    return card(ft.Column([
        ft.Text("IMPORT FROM EXCEL", size=10, color=t.ACCENT,
                weight=ft.FontWeight.BOLD),
        ft.Text("Upload an .xlsx or .csv file with one patient per row. The "
                "first row must hold these headings: " + ", ".join(NEEDED)
                + ". Patient IDs are assigned automatically.",
                color=t.MUTED, size=12),
        ft.Row([ft.OutlinedButton(content="Choose Excel file",
                                  icon=ft.Icons.UPLOAD_FILE,
                                  on_click=choose)]),
        result,
    ], spacing=12))
