"""Patient Records: table, filters, and a report view per patient."""

import sqlite3

import flet as ft

from ui import theme as t
from ui.components import badge, card, close, notify, table, title
from ui.preview import (all_patients, bmi, bmi_category, delete_patient,
                        can_toggle_flag, flag_patient, is_flagged, risk,
                        risk_details, unflag_patient)


def filtered(source, render, pager):
    """Filter bar (ID, name, risk) plus the results it controls.

    pager: the table's page; a new filter goes back to the first page.
    """
    by_id = ft.TextField(label="Filter by ID", col={"md": 3})
    by_name = ft.TextField(label="Filter by name", col={"md": 3})
    level = ft.Dropdown(
        label="Risk", value="All", col={"md": 3},
        options=[ft.DropdownOption(key=k)
                 for k in ["All", "Low", "Moderate", "High"]])
    flag = ft.Dropdown(
        label="Flag", value="All", col={"md": 3},
        options=[ft.DropdownOption(key=k)
                 for k in ["All", "Flagged", "Not flagged"]])
    results = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def apply(e=None):
        results.controls = [render([
            p for p in source()
            if (by_id.value or "").strip().lower() in p["patient_id"].lower()
            and (by_name.value or "").strip().lower() in p["name"].lower()
            and level.value in ("All", risk(p))
            and (flag.value == "All"
                 or (flag.value == "Flagged") == is_flagged(p))])]
        if e:
            results.update()

    def new_filter(e):
        pager["page"] = 0
        apply(e)

    by_id.on_change = by_name.on_change = new_filter
    level.on_select = flag.on_select = new_filter
    apply()
    return [card(ft.ResponsiveRow([by_id, by_name, level, flag])), results], apply



def toggle_flag(page, p):
    """Flag or unflag p and say so in a pop-up. Returns True when it worked."""
    was_flagged = is_flagged(p)
    who = f'{p["name"]} ({p["patient_id"]})'
    try:
        (unflag_patient if was_flagged else flag_patient)(p)
    except sqlite3.Error as error:
        notify(page, f"Could not update the flag for {who}. {error}", "error")
        return False
    notify(page, f"Unflagged {who}." if was_flagged
           else f"Flagged {who} for follow-up.")
    return True


def records(page, changed, edit, open_patient=None, back=None):
    """changed() refreshes the dashboard, edit(patient) opens the edit form.

    open_patient: show this patient's full profile first (from the flagged list).
    back: function that returns to the flagged list; None means back to records.
    """
    view = ft.Column(spacing=18,
                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def show(controls, update=True):
        view.controls = controls
        if update:
            view.update()

    def show_list(update=True):
        def toggle(p):
            if toggle_flag(page, p):
                changed()
                refresh(True)

        pager = {"page": 0}
        parts, refresh = filtered(all_patients, lambda rows: table(
            rows, on_open=show_report, flag_status=True, pager=pager,
            action=(lambda p: ("Unflag" if is_flagged(p) else "Flag")
                    if can_toggle_flag(p) else None, toggle)), pager)
        show([title("Patient records"),
              ft.Text("Click a row to open the patient report. Patients at "
                      "moderate or high risk can be flagged or unflagged.",
                      color=t.MUTED)] + parts, update)

    def detail(label, value):
        return ft.Column([
            ft.Text(label, size=11, color=t.MUTED),
            ft.Text(str(value), size=15, color=t.INK,
                    weight=ft.FontWeight.W_500),
        ], spacing=2, col={"xs": 6, "md": 3})

    def confirm_delete(p):
        def delete(e):
            close(dialog)
            who = f'{p["name"]} ({p["patient_id"]})'
            try:
                delete_patient(p)
            except (ValueError, sqlite3.Error) as error:
                notify(page, f"Could not delete {who}. {error}", "error")
                return
            changed()
            back() if back else show_list()
            notify(page, f"Deleted {who}.")

        dialog = ft.AlertDialog(
            modal=True, bgcolor=t.CARD, title=ft.Text("Delete patient record?"),
            content=ft.Text(f'{p["name"]} ({p["patient_id"]}) '
                            "will be removed."),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda e: close(dialog)),
                ft.FilledButton(content="Delete", bgcolor=t.DANGER, on_click=delete)])
        page.show_dialog(dialog)

    def show_report(p, update=True):
        grid = ft.ResponsiveRow([
            detail("Patient ID", p["patient_id"]), detail("Name", p["name"]),
            detail("Age", p["age"]), detail("Gender", p["gender"]),
            detail("Blood type", p["blood_type"]),
            detail("Height", f'{p["height"]:g} m'),
            detail("Weight", f'{p["weight"]:g} kg'),
            detail("BMI", f"{bmi(p):.1f} ({bmi_category(p)})"),
            detail("Blood pressure",
                   f'{p["bp_systolic"]:g}/{p["bp_diastolic"]:g} mmHg'),
            detail("Cholesterol", f'{p["cholesterol"]:g} mmol/L'),
            detail("Blood sugar", f'{p["sugar"]:g} mmol/L'),
            ft.Column([ft.Text("Risk level", size=11, color=t.MUTED),
                       ft.Row([badge(risk(p))])],
                      spacing=2, col={"xs": 6, "md": 3}),
        ], run_spacing=20)
        flagged_now = is_flagged(p)
        details = risk_details(p)
        if flagged_now:
            note = "This patient is flagged for follow-up."
        elif details:
            note = "Unflagged after nurse review."
        else:
            note = "Not flagged."
        if details:
            rows = [ft.Text(f"- {name}", color=t.INK, size=15)
                    for _, name, _ in details]
        else:
            rows = [ft.Text("- None", color=t.MUTED, size=15)]
        risk_card = card(ft.Column([
            ft.Row([ft.Text("Risk:", color=t.INK, size=16,
                            weight=ft.FontWeight.BOLD), badge(risk(p))]),
            *rows,
            ft.Text(note + " Screening aid only, not a diagnosis.",
                    color=t.MUTED, size=12),
        ], spacing=8))

        def flag_clicked(e):
            if toggle_flag(page, p):
                changed()
                show_report(p)

        actions = [
            ft.FilledButton(content="Edit patient", icon=ft.Icons.EDIT_OUTLINED,
                            on_click=lambda e: edit(p)),
            ft.OutlinedButton(content="Delete patient", icon=ft.Icons.DELETE_OUTLINE,
                              style=ft.ButtonStyle(color=t.DANGER),
                              on_click=lambda e: confirm_delete(p)),
        ]
        if can_toggle_flag(p):
            actions.append(ft.OutlinedButton(
                content="Unflag patient" if flagged_now else "Flag patient",
                icon=ft.Icons.FLAG_OUTLINED, on_click=flag_clicked))
        show([
            ft.Row([ft.TextButton(
                content="Back to flagged patients" if back else "Back to records",
                icon=ft.Icons.ARROW_BACK,
                on_click=lambda e: back() if back else show_list())]),
            title(p["name"]),
            card(grid),
            risk_card,
            ft.Row(actions),
        ], update)

    if open_patient:
        show_report(open_patient, update=False)
    else:
        show_list(update=False)
    return [view]
