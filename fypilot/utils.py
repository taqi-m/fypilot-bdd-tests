"""Shared helpers — Python equivalents of FYP.esc, initials() and prettySize() (main.js / dashboard.js)."""
from __future__ import annotations


def esc(value) -> str:
    """Escape text for safe HTML output (mirrors FYP.esc in main.js).

    None becomes an empty string; & < > " are replaced by entities, which is
    what stops user input such as a funding purpose from injecting markup (XSS).
    """
    text = "" if value is None else str(value)
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def initials(name: str) -> str:
    """Avatar initials: first letter of the first two words, upper-cased ("M. Waqas" -> "MW")."""
    words = [w for w in name.split(" ") if w]
    return "".join(w[0].upper() for w in words[:2])


def pretty_size(num_bytes: int) -> str:
    """Human-readable size used in the upload list (B / KB / MB)."""
    if num_bytes < 0:
        raise ValueError("size cannot be negative")
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.0f} KB"
    return f"{num_bytes / (1024 * 1024):.1f} MB"


def format_pkr(amount: int) -> str:
    """Format a rupee amount with thousands separators ("PKR 45,000")."""
    return f"PKR {int(amount):,}"
