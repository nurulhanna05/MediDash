"""Launch the MediDash application."""

from ui import create_app


def main() -> None:
    """Create and launch the Flet application."""
    app = create_app()
    app.run()


if __name__ == "__main__":
    main()
