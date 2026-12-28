"""Patient data model and health-screening logic (aligned to SAIA 1113 proposal)."""

from dataclasses import asdict, dataclass
from typing import Any

# Asian BMI cut-offs: Underweight (<18.5), Normal (18.5-22.9), Overweight (23.0-27.4), Obese (>=27.5)
BMI_THRESHOLDS = (18.5, 23.0, 27.5)
# (moderate_threshold, high_threshold)
BP_SYSTOLIC_THRESHOLDS = (120, 140)      # mmHg
SUGAR_THRESHOLDS = (7.0, 10.0)           # mmol/L


@dataclass
class Patient:
    patient_id: str
    name: str
    age: int
    gender: str
    blood_type: str
    bp_systolic: int
    bp_diastolic: int
    sugar: float
    cholesterol: float
    height: float
    weight: float
    bmi: float | None = None
    bmi_category: str | None = None
    risk_level: str | None = None

    def __post_init__(self) -> None:
        # Compute derived fields on creation when metrics are valid
        if self.height > 0 and self.weight > 0:
            self.calculate_bmi()
            self.classify_bmi()
            self.assess_risk()

    def calculate_bmi(self) -> float:
        """Calculate and store BMI (kg/m^2) from height (m) and weight (kg)."""
        if self.height <= 0 or self.weight <= 0:
            raise ValueError("Height and weight must be positive values.")
        self.bmi = round(self.weight / (self.height ** 2), 2)
        return self.bmi

    def classify_bmi(self) -> str:
        """Classify and store BMI category using Asian cut-offs."""
        bmi_val = self.bmi if self.bmi is not None else self.calculate_bmi()
        low, mid, high = BMI_THRESHOLDS

        if bmi_val < low:
            self.bmi_category = "Underweight"
        elif bmi_val < mid:
            self.bmi_category = "Normal"
        elif bmi_val < high:
            self.bmi_category = "Overweight"
        else:
            self.bmi_category = "Obese"
        return self.bmi_category

    def assess_risk(self) -> str:
        """Assess and store overall risk level from BP and blood sugar thresholds."""
        bp_mod, bp_high = BP_SYSTOLIC_THRESHOLDS
        sug_mod, sug_high = SUGAR_THRESHOLDS

        if self.bp_systolic >= bp_high or self.sugar >= sug_high:
            self.risk_level = "High"
        elif self.bp_systolic >= bp_mod or self.sugar >= sug_mod:
            self.risk_level = "Moderate"
        else:
            self.risk_level = "Low"
        return self.risk_level

    def to_dict(self) -> dict[str, Any]:
        """Return the patient using the agreed database and chart data keys."""
        return asdict(self)


def validate_age(age: int) -> None:
    """Raise ValueError when age is outside 0..120."""
    if isinstance(age, bool) or not isinstance(age, int):
        raise ValueError("Age must be a whole number.")
    if age < 0 or age > 120:
        raise ValueError("Error: Age must be between 0 and 120")


def validate_patient(patient: Patient) -> None:
    """Validate patient fields and raise ValueError for invalid input."""
    if not patient.patient_id or not patient.patient_id.strip():
        raise ValueError("Error: Patient ID cannot be empty.")
    if not patient.name or not patient.name.strip():
        raise ValueError("Error: Name cannot be empty.")

    validate_age(patient.age)

    if patient.height is None or patient.height <= 0:
        raise ValueError("Error: height must be a positive value.")
    if patient.height > 3.0:
        raise ValueError("Warning: Please enter height in metres.")

    measurements = {
        "weight": patient.weight,
        "bp_systolic": patient.bp_systolic,
        "bp_diastolic": patient.bp_diastolic,
        "sugar": patient.sugar,
        "cholesterol": patient.cholesterol,
    }
    for field_name, value in measurements.items():
        if value is None or value <= 0:
            raise ValueError(f"Error: {field_name} must be a positive value.")


def is_duplicate_id(patient_id: str, seen_ids: set[str]) -> bool:
    """Check whether an ID is already present in the supplied ID set."""
    return patient_id.strip() in seen_ids