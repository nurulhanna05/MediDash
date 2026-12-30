"""New Patient / Edit Patient form with a message under each invalid field."""

import sqlite3

import flet as ft

from ui import theme as t
from ui.components import card, notify, title
from ui.excel_import import import_card
from ui.preview import FIELDS, add_patient, next_id, update_patient
from ui.validation import WRONG_TYPE, check

def patient_form(page, patient=None, done=None, changed=lambda: None):
    labels = ["Patient ID (automatic)", "Name", "Age", "Gender", "Blood type",
              "Height (m)", "Weight (kg)", "Systolic BP", "Diastolic BP",
              "Cholesterol (mmol/L)", "Blood sugar (mmol/L)"]
    choices = {"gender": ["Female", "Male"],
               "blood_type": ["A+", "A-", "B+", "B-",
                              "AB+", "AB-", "O+", "O-"]}
    names = dict(zip(FIELDS, labels))
    inputs, errors, boxes = {}, {}, []

    def validate(key):
        value, problem = check(key, (inputs[key].value or "").strip())
        errors[key].value = problem
        errors[key].visible = bool(problem)
        return value

    def live(key):
        def handler(e):
            before = errors[key].value
            validate(key)
            problem = errors[key].value
            # Pop up once when the wrong kind of data is typed, not every key.
            if problem in WRONG_TYPE and problem != before:
                notify(page, f"{names[key]}: {problem}", "warning")
            page.update()
        return handler

    for key, label in zip(FIELDS, labels):
        value = str(patient[key]) if patient else None
        if key in choices:
            control = ft.Dropdown(
                label=label, value=value, expand=True, on_select=live(key),
                options=[ft.DropdownOption(key=c) for c in choices[key]])
        else:
            control = ft.TextField(label=label, value=value or "",
                                   on_change=live(key))
        inputs[key] = control
        errors[key] = ft.Text(color=t.DANGER, size=12, visible=False)
        boxes.append(ft.Column(
            [ft.Row([control]) if key in choices else control, errors[key]],
            col={"md": 6}, spacing=4,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    inputs["patient_id"].read_only = True
    if not patient:
        inputs["patient_id"].value = next_id()
    message = ft.Text()

    def refresh_id():
        """Show the next free ID, for example after an import."""
        if not patient:
            inputs["patient_id"].value = next_id()
            page.update()

    def save(e):
        if not patient:
            inputs["patient_id"].value = next_id()
        data = {key: validate(key) for key in FIELDS}
        top, bottom = data["bp_systolic"], data["bp_diastolic"]
        if top and bottom and top <= bottom:
            errors["bp_diastolic"].value = "Must be lower than systolic BP."
            errors["bp_diastolic"].visible = True
        wrong = [names[key] for key in FIELDS if errors[key].visible]
        if wrong:
            message.value = "Not saved. Fix the fields marked in red."
            message.color = t.DANGER
            notify(page, "Not saved. Check these fields: "
                   + ", ".join(wrong) + ".", "error")
            page.update()
            return
        try:
            if patient:
                update_patient(patient, data)
            else:
                add_patient(data)
        except (ValueError, sqlite3.Error) as error:
            message.value = f"Not saved. {error}"
            message.color = t.DANGER
            notify(page, f"Could not save the patient. {error}", "error")
        else:
            changed()
            who = f'{data["name"]} ({data["patient_id"]})'
            if patient:
                done()
                notify(page, f"Updated {who}.")
                return
            for key, control in inputs.items():
                control.value = None if key in choices else ""
            inputs["patient_id"].value = next_id()
            message.value = f'Saved {data["patient_id"]}.'
            message.color = t.ACCENT
            notify(page, f"Added {who}.")
        page.update()

    buttons = [ft.FilledButton(content="Save changes" if patient else "Save patient",
                               on_click=save)]
    if patient:
        buttons.append(ft.TextButton(content="Cancel", on_click=lambda e: done()))
    sections = [title("Edit patient" if patient else "Add a patient"),
                card(ft.Column([ft.ResponsiveRow(boxes), ft.Row(buttons),
                                message], spacing=18))]
    if not patient:
        sections.append(import_card(page, changed, refresh_id))
    return sections
