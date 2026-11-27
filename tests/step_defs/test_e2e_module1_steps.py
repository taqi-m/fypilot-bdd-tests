import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from pages.module1 import Module1Page

pytestmark = [pytest.mark.bdd, pytest.mark.e2e]

scenarios("e2e_module1.feature")


@given("I am signed in as a student on Module 1")
def open_module1(signed_in):
    page = signed_in(role="student")
    m1 = Module1Page(page)
    m1.open(m1.path)
    return m1


@when(
    parsers.parse(
        'I submit a funding request titled "{title}" for "{amount}" with purpose "{purpose}"'
    )
)
def submit_funding_request(app_page, title, amount, purpose):
    Module1Page(app_page).submit_request(title, amount, purpose)


@then(parsers.parse('the Module 1 request list contains "{title}"'))
def request_list_contains(app_page, title):
    text = Module1Page(app_page).request_list.inner_text()
    assert title in text
