"""Dashboard: five KPI cards, alert banner with View List, and charts."""

import flet as ft

from ui import theme as t
from ui.components import card, kpi, table, title
from ui.preview import (all_patients, bmi, chart_png, flagged,
                        hypertension_count, risk, unflag_patient)
# Later: build the figures with charts.py instead of preview.chart_png.


def show_flagged_list(page, changed, open_profile):
    """The 'View List' dialog. Click a row for the full patient profile."""
    holder = ft.Column()

    def render(update=True):
        rows = flagged()
        holder.controls = [
            table(rows, on_open=open_profile, action=("Unflag", unflag))
            if rows else ft.Text("All flagged patients have been reviewed.",
                                 color=t.MUTED)]
        if update:
            holder.update()

    def unflag(p):
        unflag_patient(p)
        render()
        changed()  # refresh the dashboard behind the dialog

    render(update=False)
    page.show_dialog(ft.AlertDialog(
        modal=True, bgcolor=t.CARD, title=ft.Text("Flagged patients"),
        content=ft.Container(
            ft.Column([
                ft.Text("Click a patient to see what is behind their risk. "
                        "Unflag a patient once a nurse has reviewed them.",
                        color=t.MUTED, size=12),
                holder], scroll=ft.ScrollMode.AUTO),
            width=980, height=420),
        actions=[ft.TextButton(content="Close",
                               on_click=lambda e: page.pop_dialog())]))


def dashboard(page, changed=lambda: None, open_profile=lambda p: None):
    patients = all_patients()
    total = len(patients)
    count = len(flagged())
    high = sum(risk(p) == "High" for p in patients)
    average = sum(bmi(p) for p in patients) / total if total else 0
    percent = high / total * 100 if total else 0
    banner = card(ft.Row([
        ft.Container(ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=t.DANGER),
                     padding=11, border_radius=13,
                     bgcolor=ft.Colors.with_opacity(0.10, t.DANGER)),
        ft.Column([
            ft.Text(f"{count} patients need a closer look", color=t.INK,
                    weight=ft.FontWeight.BOLD),
            ft.Text("Patients flagged for follow-up by their readings or a nurse.",
                    color=t.MUTED, size=12),
        ], spacing=3, expand=True),
        ft.TextButton(content="View list", on_click=lambda e: show_flagged_list(page, changed, open_profile),
                      style=ft.ButtonStyle(color=t.ACCENT)),
    ], spacing=14))
    header = ft.Container(
        ft.Row([
            ft.Column([
                ft.Text("MEDICAL OVERVIEW", size=10, color="#C9D9DC",
                        weight=ft.FontWeight.BOLD),
                ft.Text("A clearer view of\npatient health.", size=29,
                        color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD,
                        font_family=t.HEADING_FONT),
                ft.Text(f"Health screening summary of {total} patient records",
                        color="#DDE7E9", size=12),
            ], spacing=7, expand=True),
            ft.Container(
                ft.Icon(ft.Icons.MONITOR_HEART_OUTLINED, size=54,
                        color="#E3EEF0"),
                padding=22, border_radius=22,
                bgcolor=ft.Colors.with_opacity(0.12, "#FFFFFF")),
        ]),
        padding=28, border_radius=22,
        gradient=ft.LinearGradient(colors=[t.GRAD1, t.GRAD2]))
    charts = [("BMI by age", "bmi"),
              ("Blood pressure by age", "bp_systolic"),
              ("Cholesterol by age", "cholesterol"),
              ("Blood sugar by age", "sugar"),
              ("Blood types", "blood_type")]
    return [
        header,
        ft.ResponsiveRow([
            kpi("Screened patients", total, "Total recorded screenings",
                ft.Icons.GROUP_OUTLINED, t.ACCENT),
            kpi("Needs review", count, "Flagged for follow-up",
                ft.Icons.FLAG_OUTLINED, t.DANGER),
            kpi("High risk", f"{percent:.0f}%", "Share of all patients",
                ft.Icons.TRENDING_UP, "#D9822B"),
            kpi("Average BMI", f"{average:.1f}", "Across recorded patients",
                ft.Icons.MONITOR_WEIGHT_OUTLINED, "#8B79C9"),
            kpi("Hypertension", hypertension_count(), "Systolic BP of 140+",
                ft.Icons.FAVORITE_BORDER, "#3B8AC4"),
        ]),
        banner,
        title("Population insights", 21),
        ft.ResponsiveRow([
            card(ft.Column([title(name, 14),
                            ft.Image(src=chart_png(kind),
                                     fit=ft.BoxFit.CONTAIN)], spacing=12),
                 col={"xs": 12, "md": 6, "xl": 4})
            for name, kind in charts
        ]),
    ]
