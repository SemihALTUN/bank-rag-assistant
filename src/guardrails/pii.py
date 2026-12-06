"""Mask personal data (KVKK) before it reaches the LLM, logs or the UI.

Detected: Turkish ID number (TCKN, checksum-validated), IBAN, card number (Luhn-validated),
phone number and e-mail. Validation keeps false positives low: an 11-digit contract
number is not masked unless it passes the TCKN checksum.
"""
import re

PATTERNS = {
    "IBAN": re.compile(r"\bTR\d{2}(?:\s?\d{4}){5}\s?\d{2}\b", re.IGNORECASE),
    "CARD": re.compile(r"\b(?:\d[ -]?){15}\d\b"),
    "TCKN": re.compile(r"\b[1-9]\d{10}\b"),
    "PHONE": re.compile(r"(?<!\d)(?:\+90[\s-]?|0)?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)"),
    "EMAIL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
}


def is_valid_tckn(number: str) -> bool:
    d = [int(c) for c in number]
    if len(d) != 11 or d[0] == 0:
        return False
    tenth = ((sum(d[0:9:2]) * 7) - sum(d[1:8:2])) % 10
    eleventh = sum(d[:10]) % 10
    return d[9] == tenth and d[10] == eleventh


def is_valid_card(number: str) -> bool:
    digits = [int(c) for c in re.sub(r"\D", "", number)]
    if len(digits) != 16:
        return False
    total = 0
    for i, digit in enumerate(reversed(digits)):
        if i % 2 == 1:
            digit *= 2
            digit -= 9 if digit > 9 else 0
        total += digit
    return total % 10 == 0


VALIDATORS = {"TCKN": is_valid_tckn, "CARD": is_valid_card}


def mask_pii(text: str) -> tuple[str, list[str]]:
    """Return the masked text and the list of PII types found, e.g. (..., ["TCKN", "IBAN"])."""
    found = []
    for label, pattern in PATTERNS.items():  # order matters: IBAN and CARD before TCKN/PHONE
        def replace(match: re.Match, label=label) -> str:
            value = match.group(0)
            validator = VALIDATORS.get(label)
            if validator and not validator(re.sub(r"\D", "", value)):
                return value
            found.append(label)
            return f"[{label}]"
        text = pattern.sub(replace, text)
    return text, sorted(set(found))
