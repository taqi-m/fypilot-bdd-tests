import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from pages.login import LoginPage

pytestmark = [pytest.mark.bdd, pytest.mark.e2e]

scenarios("e2e_login.feature")


@given("I open the FYPilot login page")
def open_login_page(app_page):
    login_page = LoginPage(app_page)
    login_page.open()
    return login_page


@when(
    parsers.parse(
        'I sign in as a student with email "{email}" and password "{password}"'
    )
)
def sign_in_student(app_page, email, password):
    login_page = LoginPage(app_page)
    login_page.login(email=email, password=password)


@when(
    parsers.parse(
        'I fill in email "{email}" and password "{password}"'
    )
)
def fill_credentials(app_page, email, password):
    LoginPage(app_page).fill_credentials(email=email, password=password)


@when(parsers.parse('I select role "{role}" from the role dropdown'))
def select_role_from_dropdown(app_page, role):
    app_page.locator("#loginRole").select_option(role)


@when("I submit the login form")
def submit_login_form(app_page):
    LoginPage(app_page).submit_button.click()


@then(parsers.parse('the browser navigates to "{path}"'))
def browser_navigates(app_page, path):
    LoginPage(app_page).wait_for_path(path)
    assert path in app_page.url


@then("the login submit button remains disabled")
def submit_button_disabled(app_page):
    assert LoginPage(app_page).submit_button.is_disabled()
