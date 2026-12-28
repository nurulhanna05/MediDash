import csv
from pathlib import Path
import unittest

from models import Patient, is_duplicate_id, validate_age, validate_patient

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _parse_patient_row(row: dict[str, str]) -> Patient:
    return Patient(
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


class TestPatientLogic(unittest.TestCase):
    def _make_patient(self, **overrides):
        data = {
            "patient_id": "P101",
            "name": "Ali",
            "age": 45,
            "gender": "M",
            "blood_type": "O+",
            "bp_systolic": 118,
            "bp_diastolic": 78,
            "sugar": 5.4,
            "cholesterol": 180,
            "height": 1.72,
            "weight": 68.0,
        }
        data.update(overrides)
        return Patient(**data)

    def test_tc01_normal_patient_entry(self):
        p = self._make_patient()
        validate_patient(p)
        self.assertEqual(p.bmi, 22.99)
        self.assertEqual(p.bmi_category, "Normal")
        self.assertEqual(p.risk_level, "Low")

    def test_tc02_invalid_age_thresholds(self):
        for bad_age in (-5, 130, 150):
            with self.subTest(age=bad_age):
                with self.assertRaises(ValueError):
                    validate_age(bad_age)

    def test_tc03_asian_bmi_boundary_23(self):
        # 23.0 kg/m^2 at height 1.70m -> weight = 23.0 * 1.70^2 = 66.47
        p = self._make_patient(height=1.70, weight=66.47)
        self.assertEqual(p.bmi_category, "Overweight")

    def test_tc04_reject_bool_as_age(self):
        with self.assertRaises(ValueError):
            validate_age(True)

    def test_tc05_high_risk_bp_or_sugar(self):
        p = self._make_patient(bp_systolic=148, sugar=11.2)
        self.assertEqual(p.risk_level, "High")

    def test_tc06_empty_id_or_name_rejected(self):
        for bad_id in ("", "   "):
            with self.assertRaises(ValueError):
                validate_patient(self._make_patient(patient_id=bad_id))
        for bad_name in ("", "   "):
            with self.assertRaises(ValueError):
                validate_patient(self._make_patient(name=bad_name))

    def test_tc07_duplicate_id_detection(self):
        seen = {"P101", "P102"}
        self.assertTrue(is_duplicate_id("P101", seen))
        self.assertTrue(is_duplicate_id(" P102 ", seen))
        self.assertFalse(is_duplicate_id("P103", seen))

    def test_tc08_to_dict_contains_expected_keys(self):
        data = self._make_patient().to_dict()
        for key in ("patient_id", "bmi", "bmi_category", "risk_level"):
            self.assertIn(key, data)

    def test_sample_patients_csv_all_valid(self):
        csv_path = DATA_DIR / "sample_patients.csv"
        seen_ids: set[str] = set()
        row_count = 0

        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row_count += 1
                patient = _parse_patient_row(row)
                self.assertFalse(
                    is_duplicate_id(patient.patient_id, seen_ids),
                    f"Duplicate ID in sample CSV: {patient.patient_id}",
                )
                validate_patient(patient)
                seen_ids.add(patient.patient_id.strip())

        self.assertEqual(row_count, 150)

    def test_invalid_patients_csv_validation_and_duplicates(self):
        csv_path = DATA_DIR / "test_invalid_patients.csv"
        seen_ids: set[str] = set()

        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for index, row in enumerate(reader, start=2):
                note = (row.get("note") or "").strip()
                patient_id = (row.get("patient_id") or "").strip()

                with self.subTest(line=index, patient_id=patient_id, note=note):
                    if note.startswith("VALID:"):
                        patient = _parse_patient_row(row)
                        validate_patient(patient)
                        seen_ids.add(patient.patient_id.strip())
                    elif "duplicate patient ID" in note:
                        self.assertTrue(is_duplicate_id(patient_id, seen_ids))
                    elif note.startswith("INVALID:"):
                        failed = False
                        try:
                            patient = _parse_patient_row(row)
                            validate_patient(patient)
                        except (ValueError, KeyError, TypeError):
                            failed = True
                        self.assertTrue(
                            failed,
                            f"Expected invalid row to fail validation: line {index} ({note})",
                        )


if __name__ == "__main__":
    unittest.main()