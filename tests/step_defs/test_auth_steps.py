import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from fypilot.auth import AuthService, InvalidCredentialsError

pytestmark = [pytest.mark.bdd, pytest.mark.unit]

scenarios("auth.feature")


@pytest.fixture
def auth_ctx(store):
    return {
        "service": AuthService(store=store),
        "session": None,
        "route": None,
        "error": None,
    }


@given("a clean authentication service")
def clean_auth_service(auth_ctx):
    return auth_ctx


@when(
    parsers.parse(
        'I log in with email "{email}", password "{password}", and role "{role}"'
    )
)
def log_in(auth_ctx, email, password, role):
    session, route = auth_ctx["service"].login(email, password, role)
    auth_ctx["session"] = session
    auth_ctx["route"] = route


@when(
    parsers.parse(
        'I attempt to log in with email "{email}", password "{password}", and role "{role}"'
    )
)
def attempt_log_in(auth_ctx, email, password, role):
    try:
        auth_ctx["service"].login(email, password, role)
    except InvalidCredentialsError as exc:
        auth_ctx["error"] = exc


@then(parsers.parse('a session is created for role "{role}"'))
def session_created(auth_ctx, role):
    assert auth_ctx["session"] is not None
    assert auth_ctx["session"].role == role


@then(parsers.parse('the redirect route is "{expected_route}"'))
def redirect_route(auth_ctx, expected_route):
    assert auth_ctx["route"] == expected_route


@then("login fails with an InvalidCredentialsError")
def login_failed(auth_ctx):
    assert isinstance(auth_ctx["error"], InvalidCredentialsError)
