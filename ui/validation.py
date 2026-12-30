"""Rules for checking one patient field. Used by the form and the import."""


RANGES = {"height": (0.5, 2.5), "weight": (2, 300),
          "bp_systolic": (50, 300), "bp_diastolic": (30, 200),
          "cholesterol": (1, 20), "sugar": (1, 40)}

# Messages for the wrong kind of data, such as letters in a number field.
NOT_LETTERS = "Use letters only, no numbers or symbols."
NOT_WHOLE_NUMBER = "Enter a whole number, not text or decimals."
NOT_NUMBER = "Enter a number, not text."
WRONG_TYPE = {NOT_LETTERS, NOT_WHOLE_NUMBER, NOT_NUMBER}


def check(key, text):
    """Return (clean value, error message)."""
    if not text:
        return None, "This field is required."
    if key == "name":
        if not all(c.isalpha() or c in " '-./" for c in text):
            return None, NOT_LETTERS
        return text, ""
    if key == "age":
        if not text.isdecimal():
            return None, NOT_WHOLE_NUMBER
        if int(text) > 120:
            return None, "Enter a whole number from 0 to 120."
        return int(text), ""
    if key in RANGES:
        low, high = RANGES[key]
        try:
            number = float(text)
        except ValueError:
            return None, NOT_NUMBER
        if not low <= number <= high:
            return None, f"Must be between {low} and {high}."
        return number, ""
    return text, ""
