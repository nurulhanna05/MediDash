"""Reusable building blocks: title, card, KPI card, risk badge, table."""

import flet as ft

from ui import theme as t
from ui.preview import bmi, id_number, is_flagged, risk


def title(text, size=26):
    return ft.Text(text, size=size, color=t.INK, weight=ft.FontWeight.BOLD,
                   font_family=t.HEADING_FONT)


def card(content, col=None):
    return ft.Container(
        content, col=col, padding=20, border_radius=18,
        bgcolor=t.CARD, border=ft.Border.all(1, t.LINE),
        shadow=ft.BoxShadow(blur_radius=18, offset=ft.Offset(0, 6),
                            color=ft.Colors.with_opacity(0.10, "#3B3020")))


def kpi(label, value, note, icon, color):
    chip = ft.Container(ft.Icon(icon, color=color), padding=12,
                        border_radius=14,
                        bgcolor=ft.Colors.with_opacity(0.12, color))
    text = ft.Column([
        ft.Text(label, color=t.MUTED),
        ft.Text(str(value), size=34, weight=ft.FontWeight.BOLD, color=t.INK),
        ft.Text(note, size=12, color=t.MUTED),
    ], spacing=0, expand=True)
    return card(ft.Row([text, chip]), col={"xs": 12, "sm": 6, "xl": 2.4})


def badge(level):
    color = {"High": t.DANGER, "Moderate": "#C98A1B", "Low": "#2E9E69"}[level]
    return ft.Container(
        ft.Text(level, size=12, color=color, weight=ft.FontWeight.BOLD),
        bgcolor=ft.Colors.with_opacity(0.16, color), border_radius=20,
        padding=ft.Padding(left=10, right=10, top=4, bottom=4))



def flag_chip(p):
    """Flagged, Unflagged (reviewed by a nurse) or Not flagged."""
    if is_flagged(p):
        label, color = "Flagged", t.DANGER
    elif risk(p) != "Low":
        label, color = "Unflagged", "#2E9E69"
    else:
        label, color = "Not flagged", t.MUTED
    return ft.Container(
        ft.Text(label, size=12, color=color, weight=ft.FontWeight.BOLD),
        border=ft.Border.all(1, color), border_radius=20,
        padding=ft.Padding(left=10, right=10, top=4, bottom=4))


sort_state = {"col": 0, "up": False}  # default: newest ID first


def table(rows, on_open=None, reasons=None, action=None, flag_status=False):
    """Sortable table. on_open(patient) runs when a row is clicked."""
    if not rows:
        return card(ft.Text("No matching patients.", color=t.MUTED))
    # (heading, relative width, sort key)
    columns = [
        ("ID", 2, id_number),
        ("Patient", 4, lambda p: p["name"].lower()),
        ("Age", 1, lambda p: p["age"]),
        ("BMI", 2, bmi),
        ("BP (mmHg)", 2, lambda p: p["bp_systolic"]),
        ("Sugar", 2, lambda p: p["sugar"]),
        ("Risk", 2, lambda p: ["Low", "Moderate", "High"].index(risk(p))),
    ]
    if flag_status:
        columns.append(("Flag", 3, lambda p: is_flagged(p)))
    if reasons:
        columns.append(("Flagged readings", 5, None))
    if action:  # (button label, function called with the patient)
        columns.append(("Action", 2, None))
    box = ft.Column(spacing=0,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def text(value, color=None, size=13, bold=False):
        return ft.Text(str(value), color=color or t.INK, size=size,
                       max_lines=2, overflow=ft.TextOverflow.ELLIPSIS,
                       weight=ft.FontWeight.BOLD if bold else None)

    def line(cells, background=None, on_click=None):
        items = [ft.Container(cell, expand=width,
                              alignment=ft.Alignment.CENTER_LEFT)
                 for cell, (_, width, _) in zip(cells, columns)]
        return ft.Container(
            ft.Row(items, spacing=12), bgcolor=background,
            on_click=on_click, ink=on_click is not None,
            padding=ft.Padding(18, 12, 12, 12),
            border=ft.Border.only(bottom=ft.BorderSide(1, t.LINE)))

    def heading(index, name, key):
        items = [text(name, t.MUTED, 12, True)]
        if sort_state["col"] == index:
            items.append(ft.Icon(
                ft.Icons.ARROW_UPWARD if sort_state["up"]
                else ft.Icons.ARROW_DOWNWARD, size=14, color=t.ACCENT))

        def sort(e):
            same = sort_state["col"] == index
            sort_state.update(col=index,
                              up=not sort_state["up"] if same else True)
            build()
            box.update()

        return ft.Container(ft.Row(items, spacing=4),
                            on_click=sort if key else None)

    def person(p):
        cells = [
            text(p["patient_id"], t.MUTED),
            ft.Column([text(p["name"], bold=True),
                       text(p["gender"], t.MUTED, 11)], spacing=2),
            text(p["age"]), text(f"{bmi(p):.1f}"),
            text(f'{p["bp_systolic"]:g}/{p["bp_diastolic"]:g}'),
            text(f'{p["sugar"]:g}'),
            ft.Row([badge(risk(p))]),
        ]
        if flag_status:
            cells.append(ft.Row([flag_chip(p)]))
        if reasons:
            cells.append(text(", ".join(reasons(p)), size=12))
        if action:  # (label or function(p) giving the label, handler)
            label = action[0](p) if callable(action[0]) else action[0]
            cells.append(ft.Row([ft.OutlinedButton(
                content=label, on_click=lambda e: action[1](p))] if label else []))
        return line(cells, on_click=(lambda e: on_open(p)) if on_open else None)

    def build():
        headings = [heading(i, name, key)
                    for i, (name, _, key) in enumerate(columns)]
        col = min(sort_state["col"], len(columns) - 1)
        key = columns[col][2] or columns[0][2]
        ordered = sorted(rows, key=key, reverse=not sort_state["up"])
        box.controls = [line(headings, t.SOFT)]
        box.controls += [person(p) for p in ordered]

    build()
    frame = card(box)
    frame.padding = 0
    frame.clip_behavior = ft.ClipBehavior.ANTI_ALIAS
    return frame
