"""App shell: navigation, top bar, light/dark switch and refresh_dashboard()."""

from typing import Any

import flet as ft

from ui import theme as t
from ui.dashboard import dashboard, show_flagged_list
from ui.new_patient import patient_form
from ui.records import records


def main(page: ft.Page):
    page.title = "MediDash"
    page.padding = 0
    page.spacing = 0
    mode, current = "light", 0

    def build():
        t.set_mode(mode)
        dark = mode == "dark"
        page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT
        page.theme = ft.Theme(color_scheme_seed="#2F7A72")
        page.dark_theme = ft.Theme(color_scheme_seed="#6DBFB3")
        page.bgcolor = t.PAGE
        body = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=18)

        def refresh_dashboard():
            """Call after every save, edit, delete and CSV import."""
            if current == 0:
                body.controls = dashboard(page, refresh_dashboard, open_profile)
                page.update()

        def show(index, patient=None, back=None):
            nonlocal current
            current = index
            rail.selected_index = index
            if index == 0:
                body.controls = dashboard(page, refresh_dashboard, open_profile)
            elif index == 1:
                body.controls = patient_form(page, changed=refresh_dashboard)
            else:
                body.controls = records(page, refresh_dashboard, edit, patient, back)
            page.update()

        def open_profile(patient):
            """From the flagged list: open the patient's full profile."""
            show(2, patient, back=back_to_flagged)

        def back_to_flagged():
            """Return to the dashboard with the flagged list open again."""
            show(0)
            show_flagged_list(page, refresh_dashboard, open_profile)

        def edit(patient):
            body.controls = patient_form(
                page, patient, done=lambda: show(2),
                changed=refresh_dashboard)
            page.update()

        def toggle(e):
            nonlocal mode
            mode = "light" if dark else "dark"
            page.clean()
            build()

        def destination(icon, label):
            return ft.NavigationRailDestination(
                icon=ft.Icon(icon, color="#B1BEC6"),
                selected_icon=ft.Icon(icon, color="#FFFFFF"), label=label)

        logo = ft.Row([
            ft.Container(ft.Icon(ft.Icons.LOCAL_HOSPITAL_ROUNDED,
                                 color="#FFFFFF", size=20),
                         bgcolor=t.ACCENT, padding=10, border_radius=13),
            ft.Column([
                ft.Text("MediDash", color="#FFFFFF", size=19,
                        weight=ft.FontWeight.BOLD),
                ft.Text("PATIENT CARE", color="#9BA9B0", size=9),
            ], spacing=1),
        ], spacing=20, tight=True)
        rail = ft.NavigationRail(
            extended=True, min_extended_width=228, selected_index=0,
            bgcolor=t.SIDEBAR, indicator_color=t.NAV_ON,
            selected_label_text_style=ft.TextStyle(
                color="#FFFFFF", weight=ft.FontWeight.BOLD, size=12),
            unselected_label_text_style=ft.TextStyle(color="#B1BEC6", size=12),
            # Full width and left-aligned, so the logo lines up with the
            # icons and labels below instead of being centred.
            leading=ft.Container(logo, width=228,
                                 alignment=ft.Alignment.CENTER_LEFT,
                                 padding=ft.Padding(20, 18, 10, 20)),
            destinations=[
                destination(ft.Icons.GRID_VIEW_ROUNDED, "Dashboard"),
                destination(ft.Icons.PERSON_ADD_ALT_1_ROUNDED, "New Patient"),
                destination(ft.Icons.FOLDER_OPEN_OUTLINED, "Patient Records"),
            ],
            on_change=lambda e: show(e.control.selected_index),
        )
        topbar = ft.Container(
            ft.Row([
                ft.Column([
                    ft.Text("PATIENT MANAGEMENT", color=t.MUTED, size=9,
                            weight=ft.FontWeight.BOLD),
                    ft.Text("Welcome Back", color=t.INK, size=17,
                            weight=ft.FontWeight.BOLD),
                ], spacing=2, expand=True),
                ft.IconButton(
                    icon=(ft.Icons.LIGHT_MODE_OUTLINED if dark
                          else ft.Icons.DARK_MODE_OUTLINED),
                    tooltip="Switch appearance", icon_color=t.MUTED,
                    on_click=toggle),
            ]),
            padding=ft.Padding(30, 15, 30, 13), bgcolor=t.CARD,
            border=ft.Border.only(bottom=ft.BorderSide(1, t.LINE)))
        content = ft.Column([
            topbar,
            ft.Container(body, expand=True,
                         padding=ft.Padding(30, 26, 30, 34)),
        ], spacing=0, expand=True)
        page.add(ft.Row([rail, content], expand=True, spacing=0,
                        vertical_alignment=ft.CrossAxisAlignment.STRETCH))
        show(current)

    build()


def create_app() -> Any:
    """Return the MediDash page builder, to be started with ft.run()."""
    return main
