# MediDash — Patient Health Screening & Risk Assessment Dashboard

**SAIA 1113 Python Programming | Group 3, Section 07 (UTM KL)**

## What is MediDash?

MediDash is a desktop app for basic health screening. Nurses or clinic staff
enter each patient's readings (height, weight, blood pressure, blood sugar,
cholesterol and blood type). The app then:

- works out the patient's **BMI** and BMI category (Asian cut-offs),
- assesses a **risk level** (Low, Moderate or High) from blood pressure and
  blood sugar,
- **flags** Moderate and High risk patients for follow-up until a nurse
  reviews them,
- shows a **dashboard** of totals and charts for the whole patient group.

It is a screening aid for a university project, not a diagnostic tool.

## Features

- **Dashboard:** five summary cards (screened patients, needs review, high
  risk %, average BMI, hypertension count), a list of flagged patients, and
  charts for BMI, blood pressure, cholesterol, blood sugar and blood types.
  Click a chart to see it larger.
- **New Patient:** a form that checks every field as you type. Patient IDs
  are assigned automatically. You can also import many patients at once from
  an Excel (`.xlsx`) or `.csv` file.
- **Patient Records:** search and filter by ID, name, risk or flag status,
  open a patient's full report, and edit, delete, flag or unflag them.
- **Pop-up messages** confirm each save, edit, delete, flag and import, and
  warn when a field holds the wrong kind of data.
- **Light and dark mode** with the button at the top right.

## How to Launch

You need **Python 3.10 or newer** (developed on 3.11).

1. Clone the repository and change into its directory:

   ```bash
   git clone https://github.com/nurulhanna05/MediDash.git
   cd MediDash
   ```

2. Install the dependencies (Flet, Matplotlib and openpyxl):

   ```bash
   pip install -r requirements.txt
   ```

3. Start the app:

   ```bash
   python main.py
   ```

   The MediDash window opens. Close the window to stop the app.

The first launch creates an empty database at `data/medidash.db`. To try the
app with example patients, open **New Patient**, choose **Choose Excel file**
under *Import from Excel*, and pick `data/sample_patients.csv`.

## Running the Tests

```bash
python -m unittest discover -s tests
```

## Module Contracts

- `models.py` defines `Patient`, screening logic, and input validation.
- `database.py` persists patients in SQLite (add, update, delete, search,
  filter, CSV import) and returns patient dictionaries.
- `charts.py` accepts a list of patient dictionaries and returns statistics
  and chart figures.
- `ui/` is the Flet user interface (dashboard, patient form, records,
  Excel import). Only `ui/preview.py` talks to the other modules; the
  screens never use SQL or BMI logic directly.
- `main.py` wires the UI entry point to the Flet runner.

Patient dictionaries use these keys: `patient_id`, `name`, `age`, `gender`,
`blood_type`, `bp_systolic`, `bp_diastolic`, `sugar`, `cholesterol`, `height`,
`weight`, `bmi`, `bmi_category`, and `risk_level`.

## Work Division & File Ownership

| Role | Member | Files owned | Report sections |
| --- | --- | --- | --- |
| 1. Database & Integration | TBD | `database.py`, `main.py`, `data/sample_patients.csv` | System Design, Architecture, Contributions |
| 2. User Interface (Flet) | TBD | `ui/` | Dashboard UI & Screenshots |
| 3. Statistics & Charts | TBD | `charts.py` | Data Visualization & Results |
| 4. Patient Logic & Testing | TBD | `models.py`, `tests/test_logic.py` | Testing Table (TC-01 to TC-08), OOP/Logic |

