"""Screening statistics and Matplotlib chart generation."""

import math
from typing import Any

from matplotlib.figure import Figure

from models import (BMI_THRESHOLDS, BP_SYSTOLIC_THRESHOLDS,
                    SUGAR_THRESHOLDS)

# Colours used when the caller does not pass its own (light theme).
DEFAULT_STYLE = {
    "card": "#FFFFFF", "ink": "#18343B", "muted": "#71848A",
    "line": "#E3ECEE", "accent": "#287F78",
    "low": "#2E9E69", "moderate": "#E5A11C", "high": "#C65F5B",
    "underweight": "#3B8AC4",
}

BMI_CLASSES = ["Underweight", "Normal", "Overweight", "Obese"]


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

    # Suspected hypertension: systolic BP at or above the high limit (140).
    bp_count = sum(
        1 for p in patients
        if p.get("bp_systolic") is not None
        and float(p["bp_systolic"]) >= BP_SYSTOLIC_THRESHOLDS[1]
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


def _new_chart(style: dict[str, str]) -> tuple[Figure, Any]:
    """One figure with the shared look: same size, no box, light grid."""
    fig = Figure(figsize=(4.4, 3), layout="constrained",
                 facecolor=style["card"])
    ax = fig.subplots()
    ax.set_facecolor(style["card"])
    ax.grid(axis="y", color=style["line"])
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(style["line"])
    ax.tick_params(colors=style["muted"], labelsize=8, length=0)
    return fig, ax


def _no_data(ax: Any, style: dict[str, str]) -> None:
    ax.text(0.5, 0.5, "No records yet", ha="center", color=style["muted"],
            transform=ax.transAxes)
    ax.axis("off")


def _histogram(
    ax: Any,
    values: list[float],
    width: float,
    limits: tuple[float, ...],
    colors: list[str],
    style: dict[str, str],
) -> None:
    """Draw value bands with threshold lines when limits are supplied."""
    low = math.floor(min(values) / width) * width
    high = math.ceil(max(values) / width) * width + width
    edges = [low + i * width for i in range(round((high - low) / width) + 1)]
    _, _, bars = ax.hist(values, bins=edges, edgecolor=style["card"],
                         linewidth=0.6)
    for bar in bars:
        band = sum(bar.get_x() >= limit for limit in limits)
        bar.set_facecolor(colors[band])
    for limit in limits:
        ax.axvline(limit, color=style["muted"], linestyle="--", linewidth=0.8)
    ax.set_ylabel("Patients", color=style["muted"], fontsize=9)


def bmi_class(bmi: float) -> str:
    """BMI class using the Asian cut-offs in models.py."""
    return BMI_CLASSES[sum(bmi >= limit for limit in BMI_THRESHOLDS)]


def _bmi_class_counts(patients: list[dict[str, Any]]) -> dict[str, int]:
    """Count patient records in each BMI class."""
    counts = {category: 0 for category in BMI_CLASSES}
    index = 0
    while index < len(patients):
        patient = patients[index]
        if patient.get("bmi") is not None:
            counts[bmi_class(float(patient["bmi"]))] += 1
        index += 1
    return counts


def _percentages(counts: list[int]) -> list[int]:
    """Whole-number percentages that always add up to exactly 100.

    Rounding each one on its own can give 101% (for example 35 + 39 + 27),
    so the leftover points go to the slices with the largest remainders.
    """
    total = sum(counts)
    exact = [n * 100 / total for n in counts]
    whole = [math.floor(x) for x in exact]
    by_remainder = sorted(range(len(counts)),
                          key=lambda i: exact[i] - whole[i], reverse=True)
    for i in by_remainder[:100 - sum(whole)]:
        whole[i] += 1
    return whole


def _pie(
    ax: Any,
    labels: list[str],
    counts: list[int],
    style: dict[str, str],
    colors: list[str] | None = None,
    donut: bool = True,
    centre: tuple[str, str] | None = None,
) -> None:
    """Pie chart with counts in the legend, slices clockwise from the top
    in legend order.

    donut=True cuts out the middle and shows centre there as (big line,
    small line; either may be empty), the number of patients by default. A full pie shows each
    slice's percentage on it instead.
    """
    total = sum(counts)
    percents = _percentages(counts)
    shape = {"startangle": 90, "counterclock": False, "colors": colors}
    if donut:
        wedges, _ = ax.pie(counts, **shape,
                           wedgeprops={"width": 0.38,
                                       "edgecolor": style["card"]})
        big, small = centre or (str(total), "patients")
        if big:
            ax.text(0, 0.14 if small else 0, big, ha="center", va="center",
                    fontsize=14, fontweight="bold", color=style["ink"])
        if small:
            ax.text(0, -0.2, small, ha="center", va="center", fontsize=7,
                    linespacing=1.3, color=style["muted"])
    else:
        wedges, _ = ax.pie(counts, **shape,
                           wedgeprops={"edgecolor": style["card"]})
        for wedge, percent in zip(wedges, percents):
            if percent >= 5:  # thinner slices are too small to hold a label
                angle = math.radians((wedge.theta1 + wedge.theta2) / 2)
                ax.text(0.68 * math.cos(angle), 0.68 * math.sin(angle),
                        f"{percent}%", ha="center", va="center",
                        color="#FFFFFF", fontsize=8, fontweight="bold")
    ax.axis("off")
    # A figure legend "outside" gets its own space, so it is never cut off.
    legend = ax.figure.legend(
        wedges, [f"{label}: {n} ({percent}%)"
                 for label, n, percent in zip(labels, counts, percents)],
        title=f"{total} patients", loc="outside right center",
        frameon=False, fontsize=8, labelcolor=style["ink"])
    legend.get_title().set_color(style["ink"])
    legend.get_title().set_fontsize(9)


def create_charts(
    patients: list[dict[str, Any]],
    style: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Create BMI, blood-pressure, cholesterol, sugar, and risk charts.

    style: colours to draw with (keys as in DEFAULT_STYLE), for example to
    match a dark theme.
    """
    style = {**DEFAULT_STYLE, **(style or {})}
    ok, warn, bad = style["low"], style["moderate"], style["high"]
    charts = {}

    # 1. BMI category distribution
    fig, ax = _new_chart(style)
    bmi_counts = _bmi_class_counts(patients)
    if sum(bmi_counts.values()):
        class_colors = [style["underweight"], ok, warn, bad]
        labels = [category for category in BMI_CLASSES if bmi_counts[category]]
        colors = [class_colors[BMI_CLASSES.index(category)]
                  for category in labels]
        _pie(ax, labels, [bmi_counts[category] for category in labels],
             style, colors, donut=False)
    else:
        _no_data(ax, style)

    charts["bmi"] = fig

    # 2. Blood Pressure Chart: one point per patient, by age
    readings = [
        (p["age"], float(p["bp_systolic"]), float(p["bp_diastolic"]),
         p.get("risk_level"))
        for p in patients
        if p.get("bp_systolic") is not None
        and p.get("bp_diastolic") is not None
    ]

    fig, ax = _new_chart(style)

    if readings:
        risk_colors = {"Low": ok, "Moderate": warn, "High": bad}
        ages = [age for age, _, _, _ in readings]
        ax.scatter(ages, [s for _, s, _, _ in readings], s=30,
                   edgecolors=style["card"], linewidths=0.6,
                   c=[risk_colors.get(r, style["muted"])
                      for _, _, _, r in readings])
        ax.scatter(ages, [d for _, _, d, _ in readings], s=22, marker="^",
                   color=style["accent"], alpha=0.75, label="Diastolic")
        ax.scatter([], [], color=style["muted"], label="Systolic (by risk)")
        for limit in BP_SYSTOLIC_THRESHOLDS:
            ax.axhline(limit, color=style["muted"], linestyle="--",
                       linewidth=0.8)
        ax.legend(frameon=False, fontsize=8, labelcolor=style["ink"])
        ax.set_xlabel("Age (years)", color=style["muted"], fontsize=9)
        ax.set_ylabel("mmHg", color=style["muted"], fontsize=9)
    else:
        _no_data(ax, style)

    charts["bp"] = fig

    # 3. Cholesterol distribution
    cholesterol = [
        float(p["cholesterol"])
        for p in patients
        if p.get("cholesterol") is not None
    ]

    fig, ax = _new_chart(style)

    if cholesterol:
        _histogram(ax, cholesterol, 0.25, (), [style["accent"]], style)
        ax.set_xlabel("Cholesterol (mmol/L)", color=style["muted"],
                      fontsize=9)
    else:
        _no_data(ax, style)

    charts["cholesterol"] = fig

    # 4. Blood sugar distribution
    glucose = [
        float(p["sugar"])
        for p in patients
        if p.get("sugar") is not None
    ]

    fig, ax = _new_chart(style)

    if glucose:
        _histogram(ax, glucose, 0.5, SUGAR_THRESHOLDS, [ok, warn, bad], style)
        ax.set_xlabel("Blood sugar (mmol/L)", color=style["muted"],
                      fontsize=9)
    else:
        _no_data(ax, style)

    charts["glucose"] = fig

    # 5. Risk-level distribution
    levels = [
        str(p["risk_level"])
        for p in patients
        if p.get("risk_level") in ("High", "Moderate", "Low")
    ]

    fig, ax = _new_chart(style)

    if levels:
        labels = ["High risk", "Moderate risk", "Low risk"]
        counts = [levels.count(level) for level in ("High", "Moderate", "Low")]
        shown = [i for i, count in enumerate(counts) if count]
        _pie(ax, [labels[i] for i in shown], [counts[i] for i in shown],
             style, [[bad, warn, ok][i] for i in shown], centre=("", ""))
    else:
        _no_data(ax, style)

    charts["risk"] = fig

    return charts
