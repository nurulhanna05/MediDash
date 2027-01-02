import unittest

import charts


def _patient(
    age: int,
    bmi: float,
    risk_level: str,
    blood_type: str,
    bp_systolic: int = 118,
    bp_diastolic: int = 78,
    sugar: float = 5.4,
    cholesterol: float = 4.8,
) -> dict:
    return {
        "age": age,
        "bmi": bmi,
        "bmi_category": charts.bmi_class(bmi),
        "risk_level": risk_level,
        "blood_type": blood_type,
        "bp_systolic": bp_systolic,
        "bp_diastolic": bp_diastolic,
        "sugar": sugar,
        "cholesterol": cholesterol,
    }


class TestDashboardCalculations(unittest.TestCase):
    def test_empty_dashboard_results_are_safe(self):
        self.assertEqual(
            charts.calculate_stats([]),
            {
                "total_patients": 0,
                "risk_percentage": 0,
                "average_bmi": 0,
                "bp_count": 0,
            },
        )
        self.assertEqual(
            set(charts.create_charts([])),
            {"bmi", "bp", "cholesterol", "glucose", "risk"},
        )

    def test_summary_and_visuals_recalculate_when_patient_data_changes(self):
        patients = [
            _patient(25, 22.0, "Low", "A+"),
            _patient(68, 30.0, "High", "O-", bp_systolic=145),
        ]
        initial_stats = charts.calculate_stats(patients)
        initial_charts = charts.create_charts(patients)

        new_patient = _patient(42, 26.0, "Moderate", "B+")
        changed_patients = [*patients, new_patient]
        changed_stats = charts.calculate_stats(changed_patients)
        changed_charts = charts.create_charts(changed_patients)

        self.assertEqual(initial_stats["total_patients"], 2)
        self.assertEqual(changed_stats["total_patients"], 3)
        self.assertEqual(changed_stats["risk_percentage"], 33.33)
        self.assertEqual(changed_stats["average_bmi"], 26.0)
        self.assertEqual(changed_stats["bp_count"], 1)

        initial_bmi_legend = initial_charts["bmi"].legends[0]
        changed_bmi_legend = changed_charts["bmi"].legends[0]
        initial_labels = [text.get_text()
                          for text in initial_bmi_legend.get_texts()]
        changed_labels = [text.get_text()
                          for text in changed_bmi_legend.get_texts()]
        self.assertIn("Normal: 1 (50%)", initial_labels)
        self.assertIn("Overweight: 1 (33%)", changed_labels)
        self.assertIn("Obese: 1 (33%)", changed_labels)

        risk_legend = changed_charts["risk"].legends[0]
        legend_labels = [text.get_text() for text in risk_legend.get_texts()]
        self.assertIn("Moderate risk: 1 (33%)", legend_labels)
        self.assertEqual(
            changed_charts["cholesterol"].axes[0].get_xlabel(),
            "Cholesterol (mmol/L)",
        )
        self.assertEqual(
            changed_charts["glucose"].axes[0].get_ylabel(),
            "Patients",
        )


if __name__ == "__main__":
    unittest.main()
