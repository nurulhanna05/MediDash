"""Patient data model and health-screening logic."""

from dataclasses import asdict, dataclass
from typing import Any


BMI_THRESHOLDS = (18.5, 25.0, 30.0)
BP_THRESHOLDS = (120, 80)
SUGAR_THRESHOLDS = (140,)


@dataclass
class Patient:
    patient_id: str
    name: str
    age: int
    gender: str
    blood_type: str
    bp_systolic: float
    bp_diastolic: float
    sugar: float
    cholesterol: float
    height: float
    weight: float
    bmi: float | None = None
    bmi_category: str | None = None
    risk_level: str | None = None

    def calculate_bmi(self) -> float:
        """Calculate and store BMI from height in metres and weight in kilograms."""
        raise NotImplementedError

    def classify_bmi(self) -> str:
        """Classify and store the patient's BMI category."""
        raise NotImplementedError

    def assess_risk(self) -> str:
        """Assess and store the patient's overall screening risk level."""
        raise NotImplementedError

    def to_dict(self) -> dict[str, Any]:
        """Return the patient using the agreed database and chart data keys."""
        return asdict(self)


def validate_age(age: int) -> None:
    """Raise ValueError when age is outside the accepted range."""
    raise NotImplementedError


def validate_patient(patient: Patient) -> None:
    """Validate patient fields and raise ValueError for invalid input."""
    raise NotImplementedError


def is_duplicate_id(patient_id: str, seen_ids: set[str]) -> bool:
    """Check whether an ID is already present in the supplied ID set."""
    raise NotImplementedError
