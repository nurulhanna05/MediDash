"""Launch the MediDash application."""

import flet as ft

from ui import create_app


def main() -> None:
    """Create and launch the Flet application."""
    ft.run(create_app())


if __name__ == "__main__":
    main()
