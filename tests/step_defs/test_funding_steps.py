import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from fypilot.funding import FundingLedger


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
