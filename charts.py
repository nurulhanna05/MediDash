
"""Screening statistics and Matplotlib chart generation."""

from typing import Any
import matplotlib.pyplot as plt


def calculate_stats(
    patients: list[dict[str, Any]]
) -> dict[str, float | int]:
    """Calculate dashboard totals, risk percentage, average BMI, and BP count."""

    total = len(patients)

    bmi_values = [
        float(p["bmi"])
        for p in patients
        if p.get("bmi") is not None
    ]

    high_risk = sum(
        1 for p in patients
        if str(p.get("risk_level", "")).strip().lower()
        in ("high", "high risk")
    )

    bp_count = sum(
        1 for p in patients
        if (
            p.get("bp_systolic") is not None
            and float(p["bp_systolic"]) >= 120
        ) or (
            p.get("bp_diastolic") is not None
            and float(p["bp_diastolic"]) >= 80
        )
    )

    average_bmi = (
        round(sum(bmi_values) / len(bmi_values), 2)
        if bmi_values else 0
    )

    risk_percentage = (
        round((high_risk / total) * 100, 2)
        if total else 0
    )

    return {
        "total_patients": total,
        "risk_percentage": risk_percentage,
        "average_bmi": average_bmi,
        "bp_count": bp_count,
    }


def create_charts(
    patients: list[dict[str, Any]],
) -> dict[str, Any]:
    """Create chart figures for BMI, BP, cholesterol, glucose, and blood type."""

    charts = {}

    # 1. BMI Chart
    bmi_values = [
        float(p["bmi"])
        for p in patients
        if p.get("bmi") is not None
    ]

    fig, ax = plt.subplots(figsize=(7, 4))

    if bmi_values:
        ax.hist(bmi_values, bins=10, edgecolor="black")
        ax.set_xlabel("BMI")
        ax.set_ylabel("Number of Patients")
    else:
        ax.text(0.5, 0.5, "No BMI data available", ha="center")

    ax.set_title("BMI Distribution")
    charts["bmi"] = fig

    # 2. Blood Pressure Chart
    systolic = [
        float(p["bp_systolic"])
        for p in patients
        if p.get("bp_systolic") is not None
    ]

    diastolic = [
        float(p["bp_diastolic"])
        for p in patients
        if p.get("bp_diastolic") is not None
    ]

    fig, ax = plt.subplots(figsize=(7, 4))

    if systolic:
        ax.plot(range(1, len(systolic) + 1), systolic,
                marker="o", label="Systolic")

    if diastolic:
        ax.plot(range(1, len(diastolic) + 1), diastolic,
                marker="o", label="Diastolic")

    ax.set_title("Blood Pressure Readings")
    ax.set_xlabel("Patient Number")
    ax.set_ylabel("Blood Pressure (mmHg)")

    if systolic or diastolic:
        ax.legend()

    ax.grid(True)
    charts["bp"] = fig

    # 3. Cholesterol Chart
    cholesterol = [
        float(p["cholesterol"])
        for p in patients
        if p.get("cholesterol") is not None
    ]

    fig, ax = plt.subplots(figsize=(7, 4))

    if cholesterol:
        ax.hist(cholesterol, bins=10, edgecolor="black")

    ax.set_title("Cholesterol Distribution")
    ax.set_xlabel("Cholesterol Level")
    ax.set_ylabel("Number of Patients")
    charts["cholesterol"] = fig

    # 4. Blood Sugar Chart
    glucose = [
        float(p["sugar"])
        for p in patients
        if p.get("sugar") is not None
    ]

    fig, ax = plt.subplots(figsize=(7, 4))

    if glucose:
        ax.hist(glucose, bins=10, edgecolor="black")

    ax.set_title("Blood Sugar Distribution")
    ax.set_xlabel("Blood Sugar Level")
    ax.set_ylabel("Number of Patients")
    charts["glucose"] = fig

    # 5. Blood Type Pie Chart
    blood_types = [
        str(p["blood_type"]).strip()
        for p in patients
        if p.get("blood_type")
    ]

    fig, ax = plt.subplots(figsize=(7, 5))

    if blood_types:
        labels = sorted(set(blood_types))
        counts = [
            blood_types.count(label) for label in labels
        ]

        ax.pie(
            counts,
            labels=labels,
            autopct="%1.1f%%",
            startangle=90
        )
    else:
        ax.text(0.5, 0.5, "No blood type data available",
                ha="center")

    ax.set_title("Blood Type Distribution")
    charts["blood_type"] = fig

    return charts
 
