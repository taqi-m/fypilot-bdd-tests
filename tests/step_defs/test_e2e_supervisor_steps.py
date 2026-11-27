import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from pages.login import LoginPage
from pages.supervisor import SupervisorPage

pytestmark = [pytest.mark.bdd, pytest.mark.e2e]

scenarios("e2e_supervisor.feature")


@given("I am signed in as a supervisor on the supervisor page")
def open_supervisor_page(app_page, test_data):
    creds = test_data["e2e_supervisor_login"]
    login = LoginPage(app_page)
    login.open()
    login.fill_credentials(creds["email"], creds["password"])
    app_page.locator("#loginRole").select_option(creds["role"])
    login.submit_button.click()
    login.wait_for_path(creds["expected"])
    return SupervisorPage(app_page)


@when(
    parsers.parse(
        "I set rubric scores to {s1:d}, {s2:d}"
    )
)
def set_rubric_scores(app_page, s1, s2):
    SupervisorPage(app_page).set_rubric_scores(str(s1), str(s2))


@then(parsers.parse('the total grade shows "{expected}"'))
def total_grade_shows(app_page, expected):
    assert expected in SupervisorPage(app_page).grade_total.inner_text()
