import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from pages.module2 import Module2Page

pytestmark = [pytest.mark.bdd, pytest.mark.e2e]

scenarios("e2e_module2.feature")


@given("I am signed in as a student on Module 2")
def open_module2(signed_in):
    page = signed_in(role="student")
    m2 = Module2Page(page)
    m2.open(m2.path)
    return m2


@when(parsers.parse('I search the archive for "{query}"'))
def search_archive(app_page, query):
    Module2Page(app_page).search(query, "all")


@then("the Module 2 total label is visible")
def total_label_visible(app_page):
    assert Module2Page(app_page).total_label.is_visible()
