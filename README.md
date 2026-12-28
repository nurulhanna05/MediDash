# MediDash — Patient Health Screening & Risk Assessment Dashboard

**SAIA 1113 Python Programming | Group 3, Section 07 (UTM KL)**

## Setup

1. Clone the repository and change into its directory:

   ```bash
   git clone <repo-url>
   cd MediDash
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:

   ```bash
   python main.py
   ```

The Python modules currently define the agreed interfaces; functions marked
with `NotImplementedError` still need their implementations.

## Module Contracts

- `models.py` defines `Patient`, screening logic, and input validation.
- `database.py` persists patients in SQLite (add, update, delete, search,
  filter, CSV import) and returns patient dictionaries.
- `charts.py` accepts a list of patient dictionaries and returns statistics
  and chart figures.
- `ui.py` builds the Flet application without embedding SQL or BMI logic.
- `main.py` wires the UI entry point to the Flet runner.

Patient dictionaries use these keys: `patient_id`, `name`, `age`, `gender`,
`blood_type`, `bp_systolic`, `bp_diastolic`, `sugar`, `cholesterol`, `height`,
`weight`, `bmi`, `bmi_category`, and `risk_level`.

## Work Division & File Ownership

| Role | Member | Files owned | Report sections |
| --- | --- | --- | --- |
| 1. Database & Integration | TBD | `database.py`, `main.py`, `data/sample_patients.csv` | System Design, Architecture, Contributions |
| 2. User Interface (Flet) | TBD | `ui.py` | Dashboard UI & Screenshots |
| 3. Statistics & Charts | TBD | `charts.py` | Data Visualization & Results |
| 4. Patient Logic & Testing | TBD | `models.py`, `tests/test_logic.py` | Testing Table (TC-01 to TC-08), OOP/Logic |

## Collaboration Rules

- Edit only the files assigned to your role. Coordinate before changing another
  member's files.
- Never commit `*.db` files or `__pycache__/`.
- Work on a role branch such as `feat/database` and open a pull request to
  merge into `main`.
