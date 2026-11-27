import pytest
from pytest_bdd import given, scenarios, then

from pages.dashboard import DashboardPage

pytestmark = [pytest.mark.bdd, pytest.mark.e2e]

scenarios("e2e_dashboard.feature")


@given("I am signed in as a student on the dashboard")
def open_student_dashboard(signed_in):
    page = signed_in(role="student")
    dash = DashboardPage(page)
    dash.open(dash.path)
    return dash


@then("the student welcome banner is visible")
def welcome_banner_visible(app_page):
    assert DashboardPage(app_page).welcome_name.is_visible()
