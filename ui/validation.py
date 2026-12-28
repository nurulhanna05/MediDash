"""Rules for checking one patient field. Used by the form and the import."""


RANGES = {"height": (0.5, 2.5), "weight": (2, 300),
          "bp_systolic": (50, 300), "bp_diastolic": (30, 200),
          "cholesterol": (1, 20), "sugar": (1, 40)}


def check(key, text):
    """Return (clean value, error message)."""
    if not text:
        return None, "This field is required."
    if key == "name":
        if not all(c.isalpha() or c in " '-./" for c in text):
            return None, "Use letters only, no numbers or symbols."
        return text, ""
    if key == "age":
        if not text.isdecimal() or int(text) > 120:
            return None, "Enter a whole number from 0 to 120."
        return int(text), ""
    if key in RANGES:
        low, high = RANGES[key]
        try:
            number = float(text)
        except ValueError:
            return None, "Enter a number, not text."
        if not low <= number <= high:
            return None, f"Must be between {low} and {high}."
        return number, ""
    return text, ""
