import re
def normalize_phone(raw: str):
    """'+998 90 123-45-67', '90 123 45 67', '998901234567' -> '998901234567'.
    Noto'g'ri bo'lsa None qaytaradi."""
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 9:
        digits = "998" + digits
    return digits if re.fullmatch(r"998\d{9}", digits) else None


