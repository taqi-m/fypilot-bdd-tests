"""TC-V: form-validation rules (login, sign-up, funding, proposal, contact)."""
import pytest

from fypilot import validators as v

pytestmark = pytest.mark.unit            # applies the `unit` marker to every test in this file


# ---- University e-mail ---------------------------------------------------- #
@pytest.mark.parametrize("email", [
    "w.saqib@student.nu.edu.pk",
    "tahir@faculty.nu.edu.pk",
    "l123456@lhr.nu.edu.pk",
    "f230341@cfd.nu.edu.pk",
    "  padded@isb.nu.edu.pk  ",          # surrounding spaces are trimmed
])
def test_valid_university_emails_are_accepted(email):
    assert v.is_university_email(email) is True


@pytest.mark.parametrize("email", [
    "student@gmail.com",
    "student@nu.edu.pk",                 # campus sub-domain is required
    "student@lhr.nu.edu.pk.evil.com",    # suffix spoofing
    "no-at-sign.nu.edu.pk",
    "",
    None,
    "student@..nu.edu.pk",               # malformed domain (empty labels)
    "student@-.nu.edu.pk",               # malformed domain (label is only a hyphen)
], ids=["gmail", "no-campus", "spoofed-suffix", "no-at", "empty", "none",
        "double-dot-domain", "hyphen-label"])
def test_invalid_university_emails_are_rejected(email):
    assert v.is_university_email(email) is False


# ---- Password: boundary-value analysis ------------------------------------ #
@pytest.mark.parametrize("password, expected", [
    ("", False),
    ("1234567", False),    # 7 chars  -> just below the limit
    ("12345678", True),    # 8 chars  -> exactly on the limit
    ("123456789", True),   # 9 chars  -> just above the limit
])
def test_password_minimum_length_boundaries(password, expected):
    assert v.is_valid_password(password) is expected


# ---- Funding amount -------------------------------------------------------- #
@pytest.mark.parametrize("amount, expected", [
    ("999", False), ("1000", True), ("45000", True), ("9999999", True),
    ("10000000", False), ("45,000", False), ("-5000", False), ("12.5k", False),
    (" 25000 ", True),
])
def test_funding_amount_format(amount, expected):
    assert v.is_valid_amount(amount) is expected


@pytest.mark.parametrize("amount", ["0000", "0000000"])
def test_zero_funding_amount_is_rejected(amount):
    """Requirement: a funding request must ask for a positive amount of money."""
    assert v.is_valid_amount(amount) is False


# ---- Whole forms (dictionaries of errors) --------------------------------- #
def test_signup_valid_form_has_no_errors():
    assert v.validate_signup("M. Waqas", "23F-3041", "w@student.nu.edu.pk", "12345678", True) == {}


def test_signup_reports_every_invalid_field_at_once():
    errors = v.validate_signup("Al", "", "x@gmail.com", "123", False)
    assert set(errors) == {"name", "roll", "email", "password", "agree"}
    assert "min 3 characters" in errors["name"]


def test_proposal_uses_module1_specific_amount_message():
    errors = v.validate_proposal("FYPilot", "12", "Cloud hosting")
    assert list(errors) == ["amount"]
    assert "4–7 digits" in errors["amount"]


@pytest.mark.parametrize("name, email, msg, bad", [
    ("Waqas", "w@x.com", "Hello team", set()),
    ("", "w@x.com", "Hello team", {"name"}),
    ("Waqas", "not-an-email", "Hello team", {"email"}),
    ("Waqas", "w@x.com", "Hi", {"message"}),
])
def test_contact_form_rules(name, email, msg, bad):
    assert set(v.validate_contact(name, email, msg)) == bad
