import unittest
from models import Patient, is_duplicate_id, validate_age, validate_patient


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


if __name__ == "__main__":
    unittest.main()