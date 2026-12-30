"""Reusable building blocks: title, card, KPI card, risk badge, table."""

import asyncio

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
    # Label beside the icon in a two-line slot, so the numbers line up
    # across cards whether or not a label wraps.
    top = ft.Row([
        ft.Container(ft.Text(label, color=t.MUTED, max_lines=2,
                             overflow=ft.TextOverflow.ELLIPSIS),
                     height=44, expand=True),
        chip,
    ], vertical_alignment=ft.CrossAxisAlignment.START)
    box = card(ft.Column([
        top,
        ft.Text(str(value), size=34, weight=ft.FontWeight.BOLD, color=t.INK),
        ft.Text(note, size=12, color=t.MUTED, max_lines=2,
                overflow=ft.TextOverflow.ELLIPSIS),
    ], spacing=0), col={"xs": 12, "sm": 6, "xl": 2.4})
    box.height = 172  # same size for all five cards
    return box


def badge(level):
    color = {"High": t.DANGER, "Moderate": "#C98A1B", "Low": "#2E9E69"}[level]
    return ft.Container(
        ft.Text(level, size=12, color=color, weight=ft.FontWeight.BOLD),
        bgcolor=ft.Colors.with_opacity(0.16, color), border_radius=20,
        padding=ft.Padding(left=10, right=10, top=4, bottom=4))



def close(dialog):
    """Close this dialog. page.pop_dialog() closes whatever opened last,
    which can be a pop-up message instead of the dialog."""
    dialog.open = False
    dialog.update()


def _message(message, kind):
    """Colour and icon-plus-text row for a success, error or warning."""
    color, icon = {
        "success": ("#2E9E69", ft.Icons.CHECK_CIRCLE_OUTLINE),
        "error": (t.DANGER, ft.Icons.ERROR_OUTLINE),
        "warning": ("#C98A1B", ft.Icons.WARNING_AMBER_ROUNDED),
    }[kind]
    return color, ft.Row([ft.Icon(icon, color="#FFFFFF"),
                          ft.Text(message, color="#FFFFFF", expand=True)],
                         spacing=12)


def notify(page, message, kind="success"):
    """Pop-up message at the bottom: success, error or warning.

    It appears behind any open dialog, so inside a dialog use dialog_notice.
    """
    color, row = _message(message, kind)
    page.show_dialog(ft.SnackBar(
        row, bgcolor=color, behavior=ft.SnackBarBehavior.FLOATING,
        width=460, show_close_icon=True, close_icon_color="#FFFFFF",
        duration=ft.Duration(seconds=4 if kind == "success" else 6)))


def dialog_notice(page):
    """The same message, shown at the top of a dialog for a few seconds.

    Returns (control to put in the dialog, show(message, kind)).
    """
    slot = ft.Container(visible=False, border_radius=12,
                        padding=ft.Padding(16, 10, 16, 10))

    def show(message, kind="success"):
        slot.bgcolor, slot.content = _message(message, kind)
        slot.visible = True
        slot.data = shown = object()  # a newer message cancels this hide
        slot.update()

        async def hide():
            await asyncio.sleep(4 if kind == "success" else 6)
            if slot.data is shown:
                slot.visible = False
                slot.update()

        page.run_task(hide)

    return slot, show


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
# Rows shown at once. Drawing all 150 rows made each click take ~2 seconds.
PAGE_SIZE = 25


def table(rows, on_open=None, reasons=None, action=None, flag_status=False,
          pager=None):
    """Sortable table, PAGE_SIZE rows at a time. on_open(patient) runs when
    a row is clicked.

    pager: {"page": 0} dict owned by the caller, so the page is kept when
    the table is rebuilt (for example after flagging a patient).
    """
    pager = {"page": 0} if pager is None else pager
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
            pager["page"] = 0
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
        pages = -(-len(ordered) // PAGE_SIZE)  # rounded up
        pager["page"] = min(pager["page"], pages - 1)  # e.g. last row removed
        start = pager["page"] * PAGE_SIZE
        shown = ordered[start:start + PAGE_SIZE]
        box.controls = [line(headings, t.SOFT)]
        box.controls += [person(p) for p in shown]
        if pages > 1:
            box.controls.append(footer(start, len(shown), len(ordered),
                                       pages))

    def turn(step):
        pager["page"] += step
        build()
        box.update()

    def footer(start, count, total, pages):
        first, last = pager["page"] == 0, pager["page"] == pages - 1
        return ft.Container(ft.Row([
            text(f"Showing {start + 1}–{start + count} of {total}",
                 t.MUTED, 12),
            ft.Row([
                ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Previous page",
                              icon_color=t.ACCENT,
                              disabled_color=t.LINE, disabled=first,
                              on_click=lambda e: turn(-1)),
                text(f"Page {pager['page'] + 1} of {pages}", t.MUTED, 12),
                ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Next page",
                              icon_color=t.ACCENT,
                              disabled_color=t.LINE, disabled=last,
                              on_click=lambda e: turn(1)),
            ], spacing=4),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.Padding(18, 4, 8, 4))

    build()
    frame = card(box)
    frame.padding = 0
    frame.clip_behavior = ft.ClipBehavior.ANTI_ALIAS
    return frame
