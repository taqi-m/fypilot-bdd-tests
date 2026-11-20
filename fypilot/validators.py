"""Form-validation rules of FYPilot, ported 1:1 from login.js, dashboard.js and module1.js."""
from __future__ import annotations

import re

#: University e-mail rule from login.js: user@<campus>.nu.edu.pk
#: FIX (Run 1, defect D3): every domain label must be well-formed, so "x@..nu.edu.pk" is rejected
EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+nu\.edu\.pk$")
#: Generic e-mail rule used by the contact and forgot-password forms
ANY_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
#: Funding amount rule: 4 to 7 digits (PKR 1,000 – 9,999,999)
#: FIX (Run 1, defect D2): first digit 1-9, so "0000" (PKR 0) is rejected
AMOUNT_RE = re.compile(r"^[1-9]\d{3,6}$")

MIN_PASSWORD = 8


def is_university_email(email: str) -> bool:
    """True when the address belongs to a FAST-NUCES domain (*.nu.edu.pk)."""
    return bool(EMAIL_RE.match((email or "").strip()))


def is_any_email(email: str) -> bool:
    return bool(ANY_EMAIL_RE.match((email or "").strip()))


def is_valid_password(password: str) -> bool:
    return len(password or "") >= MIN_PASSWORD


def is_valid_amount(amount: str) -> bool:
    """Funding amount in PKR, 4-7 digits."""
    return bool(AMOUNT_RE.match((amount or "").strip()))


def validate_signup(name: str, roll: str, email: str, password: str, agree: bool) -> dict:
    """Return {field: error message} for the sign-up modal; empty dict means valid."""
    errors = {}
    if len((name or "").strip()) < 3:
        errors["name"] = "Full name is required (min 3 characters)."
    if not (roll or "").strip():
        errors["roll"] = "Roll number is required."
    if not is_university_email(email):
        errors["email"] = "Use your @*.nu.edu.pk university email."
    if not is_valid_password(password):
        errors["password"] = "Password must be at least 8 characters."
    if not agree:
        errors["agree"] = "Please accept the code of conduct."
    return errors


def validate_funding(amount: str, purpose: str) -> dict:
    """Dashboard funding modal rules."""
    errors = {}
    if not is_valid_amount(amount):
        errors["amount"] = "Enter a valid amount in PKR (e.g. 45000)."
    if len((purpose or "").strip()) < 5:
        errors["purpose"] = "Describe the purpose (min 5 characters)."
    return errors


def validate_proposal(title: str, amount: str, purpose: str) -> dict:
    """Module 1 'Submit Proposal & Funding Request' rules."""
    errors = {}
    if len((title or "").strip()) < 3:
        errors["title"] = "Proposal title is required (min 3 characters)."
    errors.update(validate_funding(amount, purpose))
    if "amount" in errors:
        errors["amount"] = "Enter a valid amount in PKR (4–7 digits, e.g. 25000)."
    return errors


def validate_contact(name: str, email: str, message: str) -> dict:
    """Landing-page contact form rules."""
    errors = {}
    if not (name or "").strip():
        errors["name"] = "Please enter your name."
    if not is_any_email(email):
        errors["email"] = "Please enter a valid email address."
    if len((message or "").strip()) < 5:
        errors["message"] = "Message should be at least 5 characters."
    return errors
