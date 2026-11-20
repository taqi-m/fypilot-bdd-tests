"""TC-F: funding requests and the supervisor-only approval (restricted function)."""
from unittest.mock import Mock

import pytest

from fypilot.funding import AlreadyProcessed, FundingLedger, PermissionDenied, ValidationError
from fypilot.utils import format_pkr

pytestmark = pytest.mark.unit


def test_fixture_starts_with_sample_request(ledger):
    assert len(ledger) == 1
    assert ledger.items[0].status == "Pending"


def test_valid_submission_is_added_with_next_id(ledger):
    req = ledger.submit("AgriSense", "25000", "IoT sensors and boards")
    assert (req.id, req.amount, req.status) == (2, 25000, "Pending")
    assert len(ledger) == 2


def test_invalid_submission_raises_with_all_field_errors(ledger):
    with pytest.raises(ValidationError) as exc_info:
        ledger.submit("", "12", "hi")
    assert set(exc_info.value.errors) == {"title", "amount", "purpose"}
    assert len(ledger) == 1                                  # nothing stored


def test_supervisor_can_approve(ledger, supervisor):
    assert ledger.approve(supervisor, 1).status == "Approved"


def test_supervisor_can_reject(ledger, supervisor):
    assert ledger.reject(supervisor, 1).status == "Rejected"


@pytest.mark.security
@pytest.mark.parametrize("role", ["student", "panelist", "coordinator", "library"])
def test_only_supervisor_may_approve(ledger, make_session, role):
    with pytest.raises(PermissionDenied, match="Supervisor"):
        ledger.approve(make_session(role), 1)
    assert ledger.get(1).status == "Pending"                 # state unchanged


def test_request_cannot_be_processed_twice(ledger, supervisor):
    ledger.approve(supervisor, 1)
    with pytest.raises(AlreadyProcessed):
        ledger.reject(supervisor, 1)


def test_unknown_request_id_raises_key_error(ledger, supervisor):
    with pytest.raises(KeyError):
        ledger.approve(supervisor, 404)


def test_total_pending_ignores_processed(ledger, supervisor):
    ledger.submit("CampusRide", "15000", "Maps API credits")
    ledger.approve(supervisor, 1)
    assert ledger.total_pending() == 15000


# ---- Mocking a collaborator ------------------------------------------------ #
def test_notifier_is_called_for_each_event(supervisor):
    notifier = Mock()                                        # stands in for e-mail / toast service
    book = FundingLedger(notifier=notifier)
    req = book.submit("PhishGuard", "30000", "Threat-intel API")
    book.approve(supervisor, req.id)
    assert notifier.call_count == 2
    assert [c.args[0] for c in notifier.call_args_list] == ["submitted", "approved"]
    notifier.assert_called_with("approved", req)


@pytest.mark.parametrize("amount, text", [(45000, "PKR 45,000"), (1000, "PKR 1,000"), (9999999, "PKR 9,999,999")])
def test_pkr_formatting(amount, text):
    assert format_pkr(amount) == text
