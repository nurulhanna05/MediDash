"""TEMPORARY stand-ins so the UI runs before the other modules are ready.

Later, replace each block with the real code and change the imports:
  data and add/update/delete -> database.py
  bmi, risk, classification  -> models.py
  chart_png and statistics   -> charts.py
Only this file needs to change; the screens never touch the data directly.
"""

from io import BytesIO

from matplotlib.figure import Figure

from ui import theme as t

# ---------- DUMMY DATA (replace with database.py later) ----------
FIELDS = ["patient_id", "name", "age", "gender", "blood_type", "height",
          "weight", "bp_systolic", "bp_diastolic", "cholesterol", "sugar"]
ROWS = [
    ("P001", "Aina", 23, "Female", "O+", 1.60, 52, 112, 72, 4.3, 5.1),
    ("P002", "Ben", 31, "Male", "A+", 1.75, 80, 128, 82, 5.0, 5.6),
    ("P003", "Chong", 45, "Male", "B+", 1.70, 78, 142, 91, 5.8, 6.4),
    ("P004", "Devi", 52, "Female", "AB+", 1.58, 66, 135, 86, 5.5, 7.8),
    ("P005", "Emir", 60, "Male", "O-", 1.68, 82, 150, 95, 6.1, 10.4),
    ("P006", "Farah", 29, "Female", "A+", 1.63, 55, 116, 75, 4.5, 5.0),
    ("P007", "Gopal", 67, "Male", "O+", 1.66, 70, 148, 90, 6.0, 8.2),
    ("P008", "Hui Min", 38, "Female", "B+", 1.62, 68, 124, 80, 5.1, 5.9),
    ("P009", "Irfan", 41, "Male", "O+", 1.73, 86, 131, 85, 5.4, 6.2),
    ("P010", "Julia", 55, "Female", "A-", 1.57, 70, 139, 88, 5.9, 7.1),
    ("P011", "Kumar", 48, "Male", "B+", 1.71, 75, 126, 81, 5.2, 6.0),
    ("P012", "Lina", 72, "Female", "AB+", 1.55, 60, 155, 92, 6.3, 11.0),
]
patients = [dict(zip(FIELDS, row)) for row in ROWS]


# ---------- PLACEHOLDER RULES (replace with models.py later) ----------
def bmi(p):
    return p["weight"] / p["height"] ** 2


def risk(p):
    if p["bp_systolic"] >= 140 or p["sugar"] >= 10:
        return "High"
    if p["bp_systolic"] >= 120 or p["sugar"] >= 7:
        return "Moderate"
    return "Low"


# Patients a nurse has unflagged after reviewing them. The database needs a
# matching column (for example "reviewed") to keep this between sessions.
reviewed_ids = set()

def is_flagged(p):
    return risk(p) != "Low" and p["patient_id"] not in reviewed_ids


def flagged():
    return [p for p in patients if is_flagged(p)]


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
    last_id = max([last_id] + [id_number(p) for p in patients])
    return f"P{last_id + 1:03d}"


def bmi_category(p):
    value = bmi(p)
    if value < 18.5:
        return "Underweight"
    if value < 23:
        return "Normal"
    return "Overweight" if value < 27.5 else "Obese"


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
    return sum(p["bp_systolic"] >= 140 for p in patients)


# ---- storage (replace with database.py) ----
def add_patient(data):
    patients.append(data)


def update_patient(patient, data):
    # Changed readings mean the patient must be reviewed again.
    if any(patient[k] != data[k] for k in ("bp_systolic", "bp_diastolic", "sugar")):
        reviewed_ids.discard(patient["patient_id"])
    patient.update(data)


def delete_patient(patient):
    reviewed_ids.discard(patient["patient_id"])
    patients.remove(patient)


# ---------- PLACEHOLDER CHARTS (replace with charts.py later) ----------
def chart_png(kind):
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
