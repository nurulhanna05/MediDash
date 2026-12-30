"""Bridge between the screens and the rest of MediDash.

  data and add/update/delete -> database.py (SQLite)
  bmi, risk, classification  -> models.py (stored with each patient)
  statistics and charts      -> charts.py (figures turned into PNGs here)
Only this file talks to those modules; the screens never touch the data directly.
"""

from io import BytesIO
from pathlib import Path

import charts
import database
from models import Patient, validate_patient
from ui import theme as t

# ---------- DATA (database.py) ----------
FIELDS = ["patient_id", "name", "age", "gender", "blood_type", "height",
          "weight", "bp_systolic", "bp_diastolic", "cholesterol", "sugar"]
# Next to the code, so the same file is used whatever folder the app starts in.
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "medidash.db"
database.setup_database(DB_PATH)


def all_patients():
    """Every patient in the database, as dictionaries."""
    return database.get_all_patients(DB_PATH)


# ---------- RULES (models.py works these out when a patient is saved) ----------
def bmi(p):
    return p["bmi"]


def risk(p):
    return p["risk_level"]


# A patient's "reviewed" column is set once a nurse has unflagged them.
def is_flagged(p):
    return risk(p) != "Low" and not p["reviewed"]


def flagged():
    return [p for p in all_patients() if is_flagged(p)]


def can_toggle_flag(p):
    """Only patients at Moderate or High risk can be flagged or unflagged."""
    return risk(p) != "Low"


def unflag_patient(p):
    database.set_reviewed(p["patient_id"], True, DB_PATH)
    p["reviewed"] = 1


def flag_patient(p):
    database.set_reviewed(p["patient_id"], False, DB_PATH)
    p["reviewed"] = 0



def id_number(p):
    digits = "".join(c for c in p["patient_id"] if c.isdigit())
    return int(digits or 0)


last_id = 0


def next_id():
    global last_id
    last_id = max([last_id] + [id_number(p) for p in all_patients()])
    return f"P{last_id + 1:03d}"


def bmi_category(p):
    return p["bmi_category"]


def reasons(p):
    found = []
    if p["bp_systolic"] >= 120:
        found.append(f'Systolic BP {p["bp_systolic"]:g} mmHg')
    if p["sugar"] >= 7:
        found.append(f'Blood sugar {p["sugar"]:g} mmol/L')
    return found


def risk_details(p):
    """What is behind a patient's risk: (level, title, explanation) items.

    Shown only in the full patient profile. Limits follow the screening rules.
    """
    items = []
    bp, sugar = p["bp_systolic"], p["sugar"]
    if bp >= 140:
        items.append(("High", "Hypertension",
                      f"Systolic BP is {bp:g} mmHg, at or above the 140 mmHg "
                      "limit. This points to suspected hypertension."))
    elif bp >= 120:
        items.append(("Moderate", "Elevated blood pressure",
                      f"Systolic BP is {bp:g} mmHg, above the normal range "
                      "(under 120 mmHg) but below the 140 mmHg high limit."))
    if sugar >= 10:
        items.append(("High", "High blood sugar",
                      f"Blood sugar is {sugar:g} mmol/L, at or above the "
                      "10.0 mmol/L high limit."))
    elif sugar >= 7:
        items.append(("Moderate", "Raised blood sugar",
                      f"Blood sugar is {sugar:g} mmol/L, above 7.0 mmol/L "
                      "but below the 10.0 mmol/L high limit."))
    return items


# ---- storage ----
def _patient(data):
    """Build a validated Patient; models.py works out BMI and risk."""
    patient = Patient(**{key: data[key] for key in FIELDS})
    validate_patient(patient)
    return patient


def add_patient(data):
    """Save a new patient. Raises ValueError or sqlite3.IntegrityError."""
    database.add_patient(_patient(data), DB_PATH)


def update_patient(patient, data):
    # Changed readings mean the patient must be reviewed again.
    changed = any(patient[k] != data[k]
                  for k in ("bp_systolic", "bp_diastolic", "sugar"))
    saved = _patient(data)
    if not database.update_patient(saved, DB_PATH):
        raise ValueError("This patient no longer exists.")
    patient.update(saved.to_dict())
    if changed:
        flag_patient(patient)


def delete_patient(patient):
    """Raises ValueError when the patient is already gone."""
    if not database.delete_patient(patient["patient_id"], DB_PATH):
        raise ValueError("This patient no longer exists.")


# ---------- STATISTICS AND CHARTS (charts.py) ----------
def stats(patients):
    """Totals, high-risk %, average BMI and hypertension count."""
    return charts.calculate_stats(patients)


# Drawing the charts is the slowest thing the app does (about half a second),
# so each finished image is kept until the data or the colours change.
CHART_FIELDS = ("patient_id", "age", "bmi", "bp_systolic", "bp_diastolic",
                "sugar", "cholesterol", "blood_type", "risk_level")
_chart_cache = {}  # (kind, dpi) -> (what it was drawn from, PNG bytes)


def chart_images(patients, dpi=160, kinds=None):
    """Charts from charts.py as PNG bytes, in the current theme.

    kinds: only these charts (for example ["bmi"]); all of them by default.
    """
    style = {"card": t.CARD, "ink": t.INK, "muted": t.MUTED, "line": t.LINE,
             "accent": t.ACCENT, "high": t.DANGER}
    # Flagging a patient changes nothing here, so it needs no redraw.
    source = (tuple(style.values()),
              tuple(tuple(p[f] for f in CHART_FIELDS) for p in patients))
    wanted = kinds or ["bmi", "bp", "cholesterol", "glucose", "blood_type"]
    stale = [kind for kind in wanted
             if _chart_cache.get((kind, dpi), (None,))[0] != source]
    if stale:
        figures = charts.create_charts(patients, style)
        for kind in stale:
            buffer = BytesIO()
            figures[kind].savefig(buffer, format="png", dpi=dpi)
            _chart_cache[kind, dpi] = (source, buffer.getvalue())
    return {kind: _chart_cache[kind, dpi][1] for kind in wanted}
