"""Clean raw PDF text: watermarks, page numbers, garbled lines, broken words."""
import re

# Lines that only carry layout noise.
WATERMARK = re.compile(r"^\s*ÖRNEKTİR\s*$", re.IGNORECASE)
PAGE_NUMBER = re.compile(r"^\s*\d{1,3}(\s*/\s*\d{1,3})?\s*$")  # "2" or "2 / 22"

# PDF kerning splits words such as "Y önetmelik" -> "Yönetmelik".
BROKEN_Y = re.compile(r"\bY (?=[öÖ])")

TURKISH_LETTERS = set("abcçdefgğhıijklmnoöprsştuüvyzqwxABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZQWX")


RARE_SYMBOLS = set("^~`{}[]<>|\\#@!$&=_")


def is_garbled(line: str, threshold: float = 0.75) -> bool:
    """Detect lines produced by broken font encodings, e.g. 'B^^^B8[;r%oz3jC!je2~gB^^^B'."""
    visible = [c for c in line if not c.isspace()]
    if not visible:
        return False
    if any(ord(c) < 32 or 127 <= ord(c) < 160 for c in visible):  # control characters
        return True
    if sum(c in RARE_SYMBOLS for c in visible) >= 2:
        return True
    if len(visible) < 8:
        return False
    normal = sum(c in TURKISH_LETTERS or c.isdigit() or c in ".,;:()-–'’\"/%" for c in visible)
    return normal / len(visible) < threshold


def is_fragment(line: str) -> bool:
    """Very short leftovers like '2o', 'Sm', 'qW' that carry no meaning."""
    stripped = line.strip()
    return 0 < len(stripped) <= 3 and not stripped.isdigit()


def clean_text(text: str) -> str:
    lines = []
    for line in text.splitlines():
        if WATERMARK.match(line) or PAGE_NUMBER.match(line) or is_garbled(line) or is_fragment(line):
            continue
        lines.append(BROKEN_Y.sub("Y", line).rstrip())
    cleaned = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", cleaned).strip()
