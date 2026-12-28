"""Run the UI alone: python -m ui"""

import flet as ft

from ui.app import create_app

ft.run(create_app())
