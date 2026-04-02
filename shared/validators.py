from __future__ import annotations


def normalize_text(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def normalize_text_lower(value: object) -> str:
    return normalize_text(value).lower()


def parse_int(value: object) -> int | None:
    text = normalize_text(value)
    if not text:
        return None
    digits = "".join(ch for ch in text if ch.isdigit())
    if not digits:
        return None
    return int(digits)
