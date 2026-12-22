"""Colours for light and dark mode. Edit the palettes here."""

PALETTES = {
    "light": dict(
        PAGE="#F1FCFF", CARD="#FFFFFF", SIDEBAR="#17343B",
        INK="#18343B", MUTED="#71848A", LINE="#E3ECEE",
        SOFT="#E8F3F1", ACCENT="#287F78", DANGER="#C65F5B",
        GRAD1="#173D45", GRAD2="#287F78", NAV_ON="#31565B",
    ),
    "dark": dict(
        PAGE="#313338", CARD="#383A40", SIDEBAR="#2B2D31",
        INK="#F2F3F5", MUTED="#B5BAC1", LINE="#45474E",
        SOFT="#3F454B", ACCENT="#3A9B8F", DANGER="#ED7770",
        GRAD1="#2B2D31", GRAD2="#287F78", NAV_ON="#41464D",
    ),
}
HEADING_FONT = "Aptos Display"


def set_mode(mode):
    """Switch the colours every other file reads as t.INK, t.CARD, ..."""
    globals().update(PALETTES[mode])


set_mode("light")
