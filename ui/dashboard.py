"""Dashboard: five KPI cards, alert banner with View List, and charts."""

import sqlite3

import flet as ft

from ui import theme as t
from ui.components import card, close, dialog_notice, kpi, table, title
from ui.preview import (all_patients, chart_images, flagged, stats,
                        unflag_patient)


def show_flagged_list(page, changed, open_profile):
    """The 'View List' dialog. Click a row for the full patient profile."""
    holder = ft.Column()
    pager = {"page": 0}  # stay on the same page after each unflag
    notice, notify = dialog_notice(page)  # page pop-ups would sit behind it

    def render(update=True):
        rows = flagged()
        holder.controls = [
            table(rows, on_open=open_patient, action=("Unflag", unflag),
                  pager=pager)
            if rows else ft.Text("All flagged patients have been reviewed.",
                                 color=t.MUTED)]
        if update:
            holder.update()

    def unflag(p):
        try:
            unflag_patient(p)
        except sqlite3.Error as error:
            notify(f'Could not unflag {p["name"]}. {error}', "error")
            return
        render()
        notify(f'Unflagged {p["name"]} ({p["patient_id"]}).')
        changed()  # refresh the dashboard behind the dialog

    def open_patient(p):
        close(dialog)
        open_profile(p)

    render(update=False)
    dialog = ft.AlertDialog(
        modal=True, bgcolor=t.CARD, title=ft.Text("Flagged patients"),
        content=ft.Container(
            ft.Column([
                notice,  # outside the scrolling list, so always in view
                ft.Column([
                    ft.Text("Click a patient to see what is behind their "
                            "risk. Unflag a patient once a nurse has "
                            "reviewed them.", color=t.MUTED, size=12),
                    holder], scroll=ft.ScrollMode.AUTO, expand=True),
            ]),
            width=980, height=420),
        actions=[ft.TextButton(content="Close",
                               on_click=lambda e: close(dialog))])
    page.show_dialog(dialog)


def show_chart(page, name, kind):
    """A larger, sharper copy of one Population insights chart."""
    image = chart_images(all_patients(), dpi=300, kinds=[kind])[kind]
    width = (page.width or 1200) / 3  # a third of the window
    dialog = ft.AlertDialog(
        bgcolor=t.CARD, title=title(name, 18),
        content=ft.Container(ft.Image(src=image, fit=ft.BoxFit.CONTAIN),
                             width=width, height=width * 480 / 704),
        actions=[ft.TextButton(content="Close",
                               on_click=lambda e: close(dialog))])
    page.show_dialog(dialog)


def chart_card(page, name, kind, image):
    """A chart on the dashboard. Click it to see it larger."""
    box = card(ft.Column([
        ft.Row([title(name, 14),
                ft.Icon(ft.Icons.OPEN_IN_FULL, size=16, color=t.MUTED,
                        tooltip="Click to enlarge")],
               alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Image(src=image, fit=ft.BoxFit.CONTAIN)], spacing=12),
        col={"xs": 12, "md": 6, "xl": 4})
    box.on_click = lambda e: show_chart(page, name, kind)
    box.ink = True
    return box


def dashboard(page, changed=lambda: None, open_profile=lambda p: None):
    patients = all_patients()
    numbers = stats(patients)
    total = numbers["total_patients"]
    count = len(flagged())
    images = chart_images(patients)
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
    charts = [("BMI categories", "bmi"),
              ("Blood pressure per patient", "bp"),
              ("Cholesterol distribution", "cholesterol"),
              ("Blood sugar distribution", "glucose"),
              ("Blood types", "blood_type")]
    return [
        header,
        ft.ResponsiveRow([
            kpi("Screened patients", total, "Total recorded screenings",
                ft.Icons.GROUP_OUTLINED, t.ACCENT),
            kpi("Needs review", count, "Flagged for follow-up",
                ft.Icons.FLAG_OUTLINED, t.DANGER),
            kpi("High risk", f'{numbers["risk_percentage"]:.0f}%',
                "Share of all patients",
                ft.Icons.TRENDING_UP, "#D9822B"),
            kpi("Average BMI", f'{numbers["average_bmi"]:.1f}',
                "Across recorded patients",
                ft.Icons.MONITOR_WEIGHT_OUTLINED, "#8B79C9"),
            kpi("Hypertension", numbers["bp_count"], "Systolic BP of 140+",
                ft.Icons.FAVORITE_BORDER, "#3B8AC4"),
        ]),
        banner,
        title("Population insights", 21),
        ft.ResponsiveRow([chart_card(page, name, kind, images[kind])
                          for name, kind in charts]),
    ]
