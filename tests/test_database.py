import csv
import tempfile
import unittest
from pathlib import Path

import database
from models import Patient


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "patients.db"
        database.setup_database(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def _patient(self, patient_id="P001"):
        return Patient(
            patient_id=patient_id,
            name="Ali",
            age=45,
            gender="Male",
            blood_type="O+",
            bp_systolic=118,
            bp_diastolic=78,
            sugar=5.4,
            cholesterol=4.8,
            height=1.72,
            weight=68,
        )

    def test_patient_crud_persists_updated_screening_values(self):
        patient = self._patient()
        database.add_patient(patient, self.db_path)

        patient.weight = 75
        patient.calculate_bmi()
        patient.classify_bmi()
        self.assertTrue(database.update_patient(patient, self.db_path))
        self.assertEqual(database.get_all_patients(self.db_path)[0]["bmi"],
                         patient.bmi)

        self.assertTrue(database.delete_patient("P001", self.db_path))
        self.assertEqual(database.get_all_patients(self.db_path), [])

    def test_csv_import_skips_invalid_and_duplicate_rows(self):
        csv_path = Path(self.temp_dir.name) / "patients.csv"
        fields = [
            "patient_id", "name", "age", "gender", "blood_type",
            "bp_systolic", "bp_diastolic", "sugar", "cholesterol",
            "height", "weight",
        ]
        rows = [
            ["P001", "Ali", 45, "Male", "O+", 118, 78, 5.4, 4.8, 1.72, 68],
            ["P001", "Duplicate", 45, "Male", "O+", 118, 78, 5.4, 4.8,
             1.72, 68],
            ["P002", "Invalid", 150, "Female", "A+", 118, 78, 5.4, 4.8,
             1.6, 60],
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(fields)
            writer.writerows(rows)

        self.assertEqual(database.import_csv(csv_path, self.db_path), 1)
        patients = database.get_all_patients(self.db_path)
        self.assertEqual([patient["patient_id"] for patient in patients],
                         ["P001"])
        self.assertIsNotNone(patients[0]["bmi"])

    def test_csv_import_reports_missing_file(self):
        missing_path = Path(self.temp_dir.name) / "missing.csv"
        with self.assertRaises(FileNotFoundError):
            database.import_csv(missing_path, self.db_path)


if __name__ == "__main__":
    unittest.main()
