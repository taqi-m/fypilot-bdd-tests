import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from fypilot.funding import FundingLedger

pytestmark = [pytest.mark.bdd, pytest.mark.unit]

scenarios("funding.feature")


@pytest.fixture
def funding_ctx():
    return {"ledger": FundingLedger(), "request": None}


@given("an empty funding ledger")
def empty_ledger(funding_ctx):
    return funding_ctx


@given(
    parsers.parse(
        'a submitted funding request for "{title}" with amount {amount:d}'
    )
)
@when(
    parsers.parse(
        'a funding request is submitted for "{title}" with amount {amount:d}'
    )
)
def submit_request(funding_ctx, title, amount):
    funding_ctx["request"] = funding_ctx["ledger"].submit(
        title, str(amount), purpose="Project requirement"
    )


@when("the funding request is approved")
def approve_request(funding_ctx, supervisor):
    req_id = funding_ctx["request"].id
    funding_ctx["request"] = funding_ctx["ledger"].approve(supervisor, req_id)


@when("the funding request is rejected")
def reject_request(funding_ctx, supervisor):
    req_id = funding_ctx["request"].id
    funding_ctx["request"] = funding_ctx["ledger"].reject(supervisor, req_id)


@then(parsers.parse("the ledger has {count:d} item"))
def ledger_count(funding_ctx, count):
    assert len(funding_ctx["ledger"].items) == count


@then(parsers.parse("the total pending amount is {expected:d}"))
def total_pending(funding_ctx, expected):
    assert funding_ctx["ledger"].total_pending() == expected


@then(parsers.parse('the request status is "{status}"'))
def request_status(funding_ctx, status):
    assert funding_ctx["request"].status == status
