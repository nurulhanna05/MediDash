"""Bridge between the screens and the rest of MediDash.

  data and add/update/delete -> database.py (SQLite)
  bmi, risk, classification  -> models.py (stored with each patient)
  chart_png and statistics   -> TEMPORARY, replace with charts.py later
Only this file talks to those modules; the screens never touch the data directly.
"""

from io import BytesIO
from pathlib import Path

from matplotlib.figure import Figure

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


# Patients a nurse has unflagged after reviewing them. The database needs a
# matching column (for example "reviewed") to keep this between sessions.
reviewed_ids = set()

def is_flagged(p):
    return risk(p) != "Low" and p["patient_id"] not in reviewed_ids


def flagged():
    return [p for p in all_patients() if is_flagged(p)]


def can_toggle_flag(p):
    """Only patients at Moderate or High risk can be flagged or unflagged."""
    return risk(p) != "Low"


def unflag_patient(p):
    reviewed_ids.add(p["patient_id"])


def flag_patient(p):
    reviewed_ids.discard(p["patient_id"])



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


def hypertension_count():
    return sum(p["bp_systolic"] >= 140 for p in all_patients())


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
    if any(patient[k] != data[k] for k in ("bp_systolic", "bp_diastolic", "sugar")):
        reviewed_ids.discard(patient["patient_id"])
    saved = _patient(data)
    database.update_patient(saved, DB_PATH)
    patient.update(saved.to_dict())


def delete_patient(patient):
    reviewed_ids.discard(patient["patient_id"])
    database.delete_patient(patient["patient_id"], DB_PATH)


# ---------- PLACEHOLDER CHARTS (replace with charts.py later) ----------
def chart_png(kind):
    patients = all_patients()
    fig = Figure(figsize=(4.4, 3), layout="constrained", facecolor=t.CARD)
    ax = fig.subplots()
    ax.set_facecolor(t.CARD)
    colors = {"Low": "#2E9E69", "Moderate": "#E5A11C", "High": t.DANGER}
    if not patients:
        ax.text(0.5, 0.5, "No records yet", ha="center", color=t.MUTED)
        ax.axis("off")
    elif kind == "blood_type":
        types = [p["blood_type"] for p in patients]
        labels = sorted(set(types))
        counts = [types.count(t) for t in labels]
        ax.pie(counts, startangle=90,
               wedgeprops={"width": 0.38, "edgecolor": t.CARD})
        ax.text(0, 0, f"{len(patients)}\npatients", ha="center",
                va="center", color=t.INK)
        ax.legend([f"{t}: {n}" for t, n in zip(labels, counts)],
                  loc="center left", bbox_to_anchor=(0.95, 0.5),
                  frameon=False, fontsize=8, labelcolor=t.INK)
    else:
        ages = [p["age"] for p in patients]
        values = [bmi(p) if kind == "bmi" else p[kind] for p in patients]
        ax.scatter(ages, values, s=45, edgecolors=t.CARD,
                   c=[colors[risk(p)] for p in patients])
        if kind == "bp_systolic":
            ax.scatter(ages, [p["bp_diastolic"] for p in patients],
                       marker="^", color=t.ACCENT, label="Diastolic")
            ax.scatter([], [], color=t.MUTED, label="Systolic")
            ax.legend(frameon=False, fontsize=8, labelcolor=t.INK)
        limits = {"bmi": [23, 27.5], "bp_systolic": [120, 140],
                  "sugar": [7, 10]}
        for limit in limits.get(kind, []):
            ax.axhline(limit, color=t.MUTED, linestyle="--", linewidth=0.8)
        ax.set_xlabel("Age (years)", color=t.MUTED)
        ax.grid(axis="y", color=t.LINE)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(colors=t.MUTED, labelsize=8, length=0)
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=160)
    return buffer.getvalue()
